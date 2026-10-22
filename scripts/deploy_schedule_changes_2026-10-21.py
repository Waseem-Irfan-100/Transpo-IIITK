"""Apply apply_schedule_changes_2026-10-21.py to the LIVE database on the transpo VM.

Only schedule tables change (trips, stop_times, stops, stop_aliases, routes, route_stops); users, feedback,
stars, pools etc. on the server are untouched. Asks for the SSH password; nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\deploy_schedule_changes_2026-10-21.py
"""
import getpass
import os
import sys
from datetime import datetime

import paramiko

HOST, USER = "10.10.0.107", "transpo"
REMOTE_DB = "/home/transpo/app/backend/transpo2.db"
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apply_schedule_changes_2026-10-21.py")
REMOTE_SCRIPT = "/home/transpo/apply_schedule_changes_2026-10-21.py"
EXPECTED_TRIPS = 274


def run(ssh, cmd):
    print(f"\n>>> {cmd}")
    _, out, err = ssh.exec_command(cmd)
    status = out.channel.recv_exit_status()
    text, e = out.read().decode(errors="replace"), err.read().decode(errors="replace")
    print(text, end="")
    if e.strip():
        print("ERR:", e)
    return status, text


ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=getpass.getpass(f"SSH password for {USER}@{HOST}: "))

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = f"/home/transpo/transpo2.before-schedule-changes-{stamp}.db"
if run(ssh, f"sqlite3 {REMOTE_DB} '.backup {backup}' 2>/dev/null || cp {REMOTE_DB} {backup}")[0] != 0:
    sys.exit("Backup failed - nothing changed.")
run(ssh, f"ls -l {backup}")

sftp = ssh.open_sftp()
sftp.put(SCRIPT, REMOTE_SCRIPT)
sftp.close()

status, out = run(ssh, f"python3 {REMOTE_SCRIPT} {REMOTE_DB}")
if status != 0:
    sys.exit("Dry run failed - nothing changed. Send this output to Claude.")
trips = next((l for l in out.splitlines() if l.startswith("trips now:")), "")
print(f"\nDry run finished: {trips} (expected {EXPECTED_TRIPS}). Nothing saved yet. Backup: {backup}")
if input("Type 'yes' to save these changes to the live database: ").strip().lower() != "yes":
    sys.exit("Not committed - live database unchanged.")

status, out = run(ssh, f"python3 {REMOTE_SCRIPT} {REMOTE_DB} --commit | tail -n 2")
print("\nDONE - live database updated." if status == 0 and "COMMITTED" in out else "\nCommit FAILED - send this output to Claude.")
print(f"To undo: cp {backup} {REMOTE_DB}")
ssh.close()
