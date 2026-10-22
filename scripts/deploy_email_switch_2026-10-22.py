"""Deploy the roll_number -> email switch (backend + database + frontend) and the smooth Back animation.

Order, so a failure leaves the live site as it was:
  1. read-only checks + a full dry run of the database migration on a COPY of the live database;
  2. you type 'yes';
  3. backup web/src, web/public, web/dist, backend/app and the database;
  4. upload frontend files, build into dist.new      (build fails -> frontend restored, stop);
  5. stop backend, migrate database, upload backend, start backend, health check
                                                       (fails -> backend + database restored, stop);
  6. swap dist.new in.
Asks for the SSH password (also used for sudo systemctl); nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\deploy_email_switch_2026-10-22.py
"""
import getpass
import hashlib
import os
import sys
import time
from datetime import datetime

import paramiko

HOST, USER = "10.10.0.107", "transpo"
APP = "/home/transpo/app"
WEB, BACK = f"{APP}/web", f"{APP}/backend"
DB = f"{BACK}/transpo2.db"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIGRATE = os.path.join(ROOT, "scripts", "migrate_roll_to_email_2026-10-22.py")
REMOTE_MIGRATE = "/home/transpo/migrate_roll_to_email_2026-10-22.py"
BACKEND_FILES = ["backend/app/main.py", "backend/app/models.py", "backend/app/schemas.py", "backend/app/db_migrate.py"]
WEB_TREES = ["web/src", "web/public"]
WEB_SINGLE = ["web/index.html", "web/vite.config.js", "web/package.json", "web/package-lock.json"]
TEXT = (".js", ".jsx", ".css", ".html", ".json", ".svg", ".py", ".txt", ".md")
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")


def digest(rel, data):
    if rel.endswith(TEXT):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def local_files():
    out = {}
    for tree in WEB_TREES:
        for dirpath, _, names in os.walk(os.path.join(ROOT, *tree.split("/"))):
            for n in names:
                p = os.path.join(dirpath, n)
                out[os.path.relpath(p, ROOT).replace("\\", "/")] = p
    for rel in WEB_SINGLE + BACKEND_FILES:
        out[rel] = os.path.join(ROOT, *rel.split("/"))
    return out


def run(ssh, cmd, pw=None, show=None, quiet=False):
    print(f"\n>>> {show or cmd}")
    i, out, err = ssh.exec_command(cmd)
    if pw:
        i.write(pw + "\n")
        i.flush()
    status = out.channel.recv_exit_status()
    text = out.read().decode(errors="replace")
    e = err.read().decode(errors="replace").replace(f"[sudo] password for {USER}: ", "")
    if not quiet:
        print(text, end="")
    if e.strip():
        print("ERR:", e)
    return status, text


local = local_files()
local_hash = {rel: digest(rel, open(p, "rb").read()) for rel, p in local.items()}

pw = getpass.getpass(f"SSH password for {USER}@{HOST}: ")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=pw)
sftp = ssh.open_sftp()

# ── 1. Read-only checks ─────────────────────────────────────────────────────
if run(ssh, f"cd {WEB} && node -v && test -d node_modules && grep -RqE 'root\\s+{WEB}/dist' /etc/nginx/sites-enabled && echo ok")[0]:
    sys.exit("Node, node_modules or the nginx root is not as expected - nothing changed. Send this output to Claude.")

hash_py = ("import hashlib,os,sys\n"
           f"T={TEXT!r}\n"
           "for a in sys.argv[1:]:\n"
           " fs=[os.path.join(d,n) for d,_,ns in os.walk(a) for n in ns] if os.path.isdir(a) else ([a] if os.path.exists(a) else [])\n"
           " for f in fs:\n"
           "  b=open(f,'rb').read()\n"
           "  b=b.replace(b'\\r\\n',b'\\n') if f.endswith(T) else b\n"
           "  print(hashlib.sha256(b).hexdigest(), f)\n")
_, listing = run(ssh, f"cd {APP} && python3 -c \"{hash_py}\" {' '.join(WEB_TREES + WEB_SINGLE)} backend/app",
                 show="hash server files", quiet=True)
remote_hash = {}
for line in listing.splitlines():
    h, _, rel = line.partition(" ")
    if "__pycache__" not in rel:
        remote_hash[rel] = h

changed = sorted(r for r in local if local_hash[r] != remote_hash.get(r))
server_only = sorted(r for r in remote_hash if r.startswith(tuple(WEB_TREES)) and r not in local)
backend_other = sorted(r for r in remote_hash if r.startswith("backend/app/") and r.endswith(".py")
                       and r not in BACKEND_FILES and os.path.exists(os.path.join(ROOT, *r.split("/")))
                       and digest(r, open(os.path.join(ROOT, *r.split("/")), "rb").read()) != remote_hash[r])
print("\nFiles to upload (new or different on the server):")
print("\n".join("  " + r for r in changed) or "  (none)")
if server_only:
    print("Only on the server (left alone):\n" + "\n".join("  " + r for r in server_only))
if backend_other:
    sys.exit("Other backend files differ from local:\n  " + "\n  ".join(backend_other) +
             "\nNot deploying - send this output to Claude.")
if any(r in changed for r in ("web/package.json", "web/package-lock.json")):
    sys.exit("package.json / package-lock.json differ - the server's node_modules may not match. "
             "Nothing changed - send this output to Claude.")

# Dry run of the migration on a copy of the live database.
sftp.put(MIGRATE, REMOTE_MIGRATE)
copy = f"/tmp/transpo2.migration-test-{stamp}.db"
backup_py = "import sqlite3,sys; s=sqlite3.connect(sys.argv[1]); d=sqlite3.connect(sys.argv[2]); s.backup(d); d.close()"
run(ssh, f"python3 -c \"{backup_py}\" {DB} {copy}", show=f"copy live database to {copy}")
status, out = run(ssh, f"python3 {REMOTE_MIGRATE} {copy} --commit")
run(ssh, f"rm -f {copy}", quiet=True)
if status != 0 or "COMMITTED" not in out:
    sys.exit("Migration test on the copy FAILED - nothing changed. Send this output to Claude.")

if input("\nAll checks passed. Type 'yes' to deploy (the backend restarts for a few seconds): ").strip().lower() != "yes":
    sys.exit("Cancelled - nothing changed.")

# ── 3. Backups ──────────────────────────────────────────────────────────────
bak = f"/home/transpo/backup-email-switch-{stamp}"
db_bak = f"{bak}/transpo2.db"
if run(ssh, f"mkdir -p {bak} && cp -a {WEB}/src {WEB}/public {WEB}/dist {bak}/ && cp -a {BACK}/app {bak}/backend_app && ls {bak}")[0]:
    sys.exit("Backup failed - nothing changed.")


def upload(rels):
    for rel in rels:
        remote = f"{APP}/{rel}"
        run(ssh, f"mkdir -p '{os.path.dirname(remote)}'", quiet=True)
        data = open(local[rel], "rb").read()
        if rel.endswith(TEXT):
            data = data.replace(b"\r\n", b"\n")
        with sftp.open(remote, "wb") as f:
            f.write(data)
    print(f"Uploaded {len(rels)} file(s).")


def restore_frontend():
    run(ssh, f"rm -rf {WEB}/src {WEB}/public {WEB}/dist.new && cp -a {bak}/src {bak}/public {WEB}/")


# ── 4. Frontend: upload and build next to the live build ───────────────────
upload([r for r in changed if r.startswith("web/")])
status, _ = run(ssh, f"cd {WEB} && rm -rf dist.new && node node_modules/vite/bin/vite.js build --outDir dist.new --emptyOutDir 2>&1 | tail -n 15; test -f dist.new/index.html")
if status:
    restore_frontend()
    sys.exit("Frontend build FAILED - frontend restored, backend and database untouched. Send this output to Claude.")

# ── 5. Backend + database ───────────────────────────────────────────────────
run(ssh, "sudo -S systemctl stop transpo-backend", pw=pw, show="sudo systemctl stop transpo-backend")
run(ssh, f"python3 -c \"{backup_py}\" {DB} {db_bak} && ls -l {db_bak}", show=f"backup database to {db_bak}")


def restore_backend(why):
    print(f"\n!!! {why} - restoring backend and database")
    run(ssh, "sudo -S systemctl stop transpo-backend", pw=pw, show="sudo systemctl stop transpo-backend")
    run(ssh, f"rm -rf {BACK}/app && cp -a {bak}/backend_app {BACK}/app && cp {db_bak} {DB}")
    run(ssh, "sudo -S systemctl start transpo-backend", pw=pw, show="sudo systemctl start transpo-backend")
    restore_frontend()
    sys.exit("Rolled back: live site unchanged. Send this output to Claude.")


status, out = run(ssh, f"python3 {REMOTE_MIGRATE} {DB} --commit")
if status != 0 or "COMMITTED" not in out:
    restore_backend("Migration failed")
upload([r for r in changed if r.startswith("backend/")])
run(ssh, "sudo -S systemctl start transpo-backend", pw=pw, show="sudo systemctl start transpo-backend")
time.sleep(6)
status, out = run(ssh, "systemctl is-active transpo-backend && curl -sf -m 5 http://127.0.0.1:8000/ && "
                       "curl -sf -m 5 -o /dev/null -w 'pools %{http_code}\\n' http://127.0.0.1:8000/pools/")
if status != 0 or "pools 200" not in out:
    run(ssh, "journalctl -u transpo-backend --no-pager -n 30 2>&1 | tail -n 30")
    restore_backend("Backend did not come up")

# ── 6. Go live with the new frontend ────────────────────────────────────────
run(ssh, f"cd {WEB} && rm -rf dist && mv dist.new dist && ls dist/assets | head -n 5")
run(ssh, "curl -s -m 5 http://127.0.0.1/ | grep -oE 'assets/index-[^\"]+\\.js' | head -n 1")
sftp.close()
ssh.close()
print(f"\nDONE - live. Backups in {bak}")
print("To undo everything (on the server):")
print(f"  sudo systemctl stop transpo-backend && rm -rf {BACK}/app {WEB}/src {WEB}/public {WEB}/dist && "
      f"cp -a {bak}/backend_app {BACK}/app && cp -a {bak}/src {bak}/public {bak}/dist {WEB}/ && "
      f"cp {db_bak} {DB} && sudo systemctl start transpo-backend")
