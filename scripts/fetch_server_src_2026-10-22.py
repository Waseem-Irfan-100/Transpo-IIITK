"""READ-ONLY: download the server's copies of the frontend files touched by the Back-button change into
scratch/server_src_2026-10-22/ so they can be compared with the local ones. Changes nothing on the server.
Asks for the SSH password; nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\fetch_server_src_2026-10-22.py
"""
import getpass
import os

import paramiko

HOST, USER = "10.10.0.107", "transpo"
APP = "/home/transpo/app"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "scratch", "server_src_2026-10-22")
FILES = [
    "web/src/components/Dashboard.jsx",
    "web/src/components/CommunitySection.jsx",
    "web/src/components/Profile.jsx",
    "web/src/components/AutoCabSection.jsx",
    "web/src/components/AuthModal.jsx",
    "web/src/components/TermsModal.jsx",
    "web/src/components/SupportModal.jsx",
    "web/src/components/SupportCarousel.jsx",
]

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=getpass.getpass(f"SSH password for {USER}@{HOST}: "))
sftp = ssh.open_sftp()
os.makedirs(OUT, exist_ok=True)
for rel in FILES:
    remote = f"{APP}/{rel}"
    st = sftp.stat(remote)
    sftp.get(remote, os.path.join(OUT, os.path.basename(rel)))
    print(f"{rel}: {st.st_size} bytes")
_, out, _ = ssh.exec_command(f"cd {APP}/web/src && ls -la --time-style=long-iso components | head -n 30; ls src.bak-* 2>/dev/null")
print(out.read().decode(errors="replace"))
sftp.close()
ssh.close()
print(f"DONE - copies saved in {OUT}. Nothing on the server was changed. Tell Claude.")
