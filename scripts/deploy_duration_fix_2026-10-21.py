"""Upload the overnight-duration fix (trip_search_service.py) to the transpo VM and restart the backend.

Safety: downloads the server's copy first and only uploads if it equals the local file minus this one-line fix,
so no server-only changes are overwritten. Asks for the SSH password; nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\deploy_duration_fix_2026-10-21.py
"""
import getpass
import os
import sys
import time
from datetime import datetime

import paramiko

HOST, USER = "10.10.0.107", "transpo"
REL = "backend/app/services/trip_search_service.py"
REMOTE = f"/home/transpo/app/{REL}"
LOCAL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *REL.split("/"))
OLD = "duration_min=hhmm_to_min(h.b_time) - hhmm_to_min(h.a_time),"
NEW = "duration_min=(hhmm_to_min(h.b_time) - hhmm_to_min(h.a_time)) % 1440,  # overnight trips wrap"


def run(ssh, cmd, stdin_text=None, show=None):
    print(f"\n>>> {show or cmd}")
    i, out, err = ssh.exec_command(cmd)
    if stdin_text:
        i.write(stdin_text + "\n")
        i.flush()
    status = out.channel.recv_exit_status()
    print(out.read().decode(errors="replace"), end="")
    e = err.read().decode(errors="replace").replace("[sudo] password for transpo: ", "")
    if e.strip():
        print("ERR:", e)
    return status


local = open(LOCAL, encoding="utf-8").read()
if NEW not in local:
    sys.exit("Local file does not contain the fix - aborting.")

pw = getpass.getpass(f"SSH password for {USER}@{HOST}: ")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=pw)
sftp = ssh.open_sftp()

with sftp.open(REMOTE, "r") as f:
    remote = f.read().decode("utf-8")
norm = lambda s: s.replace("\r\n", "\n")
if norm(remote) == norm(local):
    print("Server already has the fix.")
elif norm(remote.replace(OLD, NEW)) != norm(local):
    sys.exit("Server file differs from local in other places - NOT uploading. Send this output to Claude.")
else:
    backup = f"{REMOTE}.bak-{datetime.now():%Y%m%d_%H%M%S}"
    run(ssh, f"cp {REMOTE} {backup}")
    with sftp.open(REMOTE, "w") as f:
        f.write(norm(local).encode("utf-8"))
    print(f"Uploaded. Old file kept at {backup}")
sftp.close()

run(ssh, "sudo -S systemctl restart transpo-backend", stdin_text=pw)
time.sleep(4)
run(ssh, "systemctl is-active transpo-backend")
run(ssh, "curl -s 'http://127.0.0.1:8000/trips/search?from_stop=Pala&to_stop=Kannur'")
print("\nDONE - expect duration_min 625 above (not -815).")
ssh.close()
