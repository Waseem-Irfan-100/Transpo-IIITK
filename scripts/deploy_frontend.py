"""Deploy frontend changes (web/src, web/public, index.html, vite.config.js) to the transpo VM.
Reusable: uploads only files that differ from the server, and never touches the backend or database.

Order, so a failure leaves the live site as it was:
  1. read-only checks: Node, the nginx root, and the list of changed files;
  2. you type 'yes';
  3. backup web/src, web/public and web/dist;
  4. upload, build into dist.new      (build fails -> source restored, live site untouched);
  5. swap dist.new in.
Asks for the SSH password; nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\deploy_frontend.py
"""
import getpass
import hashlib
import os
import sys
from datetime import datetime

import paramiko

HOST, USER = "10.10.0.107", "transpo"
APP = "/home/transpo/app"
WEB = f"{APP}/web"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREES = ["web/src", "web/public"]
SINGLE = ["web/index.html", "web/vite.config.js", "web/package.json"]
TEXT = (".js", ".jsx", ".css", ".html", ".json", ".svg", ".txt", ".md")
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")


def digest(rel, data):
    if rel.endswith(TEXT):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def local_files():
    out = {}
    for tree in TREES:
        for dirpath, _, names in os.walk(os.path.join(ROOT, *tree.split("/"))):
            for n in names:
                p = os.path.join(dirpath, n)
                out[os.path.relpath(p, ROOT).replace("\\", "/")] = p
    for rel in SINGLE:
        out[rel] = os.path.join(ROOT, *rel.split("/"))
    return out


def run(ssh, cmd, show=None, quiet=False):
    print(f"\n>>> {show or cmd}")
    _, out, err = ssh.exec_command(cmd)
    status = out.channel.recv_exit_status()
    text = out.read().decode(errors="replace")
    e = err.read().decode(errors="replace")
    if not quiet:
        print(text, end="")
    if e.strip():
        print("ERR:", e)
    return status, text


local = local_files()
local_hash = {rel: digest(rel, open(p, "rb").read()) for rel, p in local.items()}

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=getpass.getpass(f"SSH password for {USER}@{HOST}: "))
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
_, listing = run(ssh, f"cd {APP} && python3 -c \"{hash_py}\" {' '.join(TREES + SINGLE)}", show="hash server files", quiet=True)
remote_hash = dict(reversed(line.split(" ", 1)) for line in listing.splitlines() if " " in line)

changed = sorted(r for r in local if local_hash[r] != remote_hash.get(r))
server_only = sorted(r for r in remote_hash if r not in local)
print("\nFiles to upload (new or different on the server):")
print("\n".join("  " + r for r in changed) or "  (none - the server is already up to date)")
if server_only:
    print("Only on the server (left alone):\n" + "\n".join("  " + r for r in server_only))
if not changed:
    sys.exit(0)
if "web/package.json" in changed:
    sys.exit("package.json differs - the server's node_modules may not match. Nothing changed - send this output to Claude.")

if input("\nType 'yes' to upload, rebuild and go live: ").strip().lower() != "yes":
    sys.exit("Cancelled - nothing changed.")

# ── 3. Backups ──────────────────────────────────────────────────────────────
bak = f"/home/transpo/backup-frontend-{stamp}"
if run(ssh, f"mkdir -p {bak} && cp -a {WEB}/src {WEB}/public {WEB}/dist {bak}/ && ls {bak}")[0]:
    sys.exit("Backup failed - nothing changed.")

# ── 4. Upload and build next to the live build ─────────────────────────────
for rel in changed:
    remote = f"{APP}/{rel}"
    run(ssh, f"mkdir -p '{os.path.dirname(remote)}'", quiet=True)
    data = open(local[rel], "rb").read()
    if rel.endswith(TEXT):
        data = data.replace(b"\r\n", b"\n")
    with sftp.open(remote, "wb") as f:
        f.write(data)
print(f"Uploaded {len(changed)} file(s).")
sftp.close()

status, _ = run(ssh, f"cd {WEB} && rm -rf dist.new && node node_modules/vite/bin/vite.js build --outDir dist.new --emptyOutDir 2>&1 | tail -n 15; test -f dist.new/index.html")
if status:
    run(ssh, f"rm -rf {WEB}/src {WEB}/public {WEB}/dist.new && cp -a {bak}/src {bak}/public {WEB}/")
    sys.exit("Build FAILED - source restored, live site unchanged. Send this output to Claude.")

# ── 5. Go live ──────────────────────────────────────────────────────────────
run(ssh, f"cd {WEB} && rm -rf dist && mv dist.new dist && ls dist/assets | head -n 5")
run(ssh, "curl -s -m 5 http://127.0.0.1/ | grep -oE 'assets/index-[^\"]+\\.js' | head -n 1")
ssh.close()
print(f"\nDONE - live. Backup in {bak}")
print(f"To undo (on the server): rm -rf {WEB}/src {WEB}/public {WEB}/dist && cp -a {bak}/src {bak}/public {bak}/dist {WEB}/")
