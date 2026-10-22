"""READ-ONLY: download the server's backend code and print the live database's user-related table layout,
so the roll_number -> email switch can be deployed safely. Changes nothing on the server.
Asks for the SSH password; nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\probe_backend_2026-10-22.py
"""
import getpass
import os
import stat

import paramiko

HOST, USER = "10.10.0.107", "transpo"
APP = "/home/transpo/app"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "scratch", "server_backend_2026-10-22")
TABLES = ["users", "pool_requests", "pool_interests", "pool_chats", "bus_stars", "push_subscriptions",
          "trip_rewards", "feedback", "issues"]

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=getpass.getpass(f"SSH password for {USER}@{HOST}: "))
sftp = ssh.open_sftp()


def fetch_dir(remote, local):
    os.makedirs(local, exist_ok=True)
    for e in sftp.listdir_attr(remote):
        r, l = f"{remote}/{e.filename}", os.path.join(local, e.filename)
        if stat.S_ISDIR(e.st_mode):
            if e.filename not in ("__pycache__",):
                fetch_dir(r, l)
        elif e.filename.endswith((".py", ".txt")):
            sftp.get(r, l)


fetch_dir(f"{APP}/backend/app", os.path.join(OUT, "app"))
for name in ("requirements.txt",):
    try:
        sftp.get(f"{APP}/backend/{name}", os.path.join(OUT, name))
    except FileNotFoundError:
        pass
sftp.close()
print(f"Backend code saved in {OUT}")


def run(cmd):
    print(f"\n>>> {cmd}")
    _, out, err = ssh.exec_command(cmd)
    out.channel.recv_exit_status()
    print(out.read().decode(errors="replace"), end="")
    e = err.read().decode(errors="replace")
    if e.strip():
        print("ERR:", e)


run(f"ls -la --time-style=long-iso {APP}/backend/*.db {APP}/backend/app/*.py | head -n 40")
run(f"grep -nE 'create_engine|DATABASE_URL|sqlite' {APP}/backend/app/database.py")
# Read-only SQLite access via Python (sqlite3 CLI may be missing); opened with mode=ro.
py = ("import sqlite3,sys\n"
      "c=sqlite3.connect('file:'+sys.argv[1]+'?mode=ro',uri=True)\n"
      f"for t in {TABLES!r}:\n"
      "    cols=[r[1] for r in c.execute(f'PRAGMA table_info({t})')]\n"
      "    n=c.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] if cols else '-'\n"
      "    print(f'{t} ({n} rows): {cols}')\n")
for db in ("transpo2.db", "transpo.db"):
    run(f"cd {APP}/backend && test -s {db} && python3 -c \"{py}\" {db} || echo '{db}: missing/empty'")
run("journalctl -u transpo-backend --no-pager -n 40 2>&1 | grep -iE 'error|exception|roll|422|500' | tail -n 20")
ssh.close()
print("\nDONE - nothing was changed. Tell Claude.")
