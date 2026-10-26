"""READ-ONLY: list the users in the live database and save them to scratch/users_<date>.csv
(scratch/ is git-ignored, so this personal data never goes to GitHub). Changes nothing on the server.
Asks for the SSH password; nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\list_users.py
"""
import csv
import getpass
import io
import os
from datetime import datetime

import paramiko

HOST, USER = "10.10.0.107", "transpo"
DB = "/home/transpo/app/backend/transpo2.db"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = ["id", "college_mail_id", "full_name", "phone_number", "user_type", "is_admin", "score", "created_at"]

# Runs on the server: opens the database read-only and prints CSV.
REMOTE = ("import csv,sqlite3,sys\n"
          "c=sqlite3.connect('file:" + DB + "?mode=ro',uri=True)\n"
          "w=csv.writer(sys.stdout)\n"
          f"w.writerow({COLS!r})\n"
          f"w.writerows(c.execute('SELECT {', '.join(COLS)} FROM users ORDER BY id'))\n")

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=getpass.getpass(f"SSH password for {USER}@{HOST}: "))
i, out, err = ssh.exec_command("python3 -")
i.write(REMOTE)
i.channel.shutdown_write()
text = out.read().decode("utf-8", errors="replace")
e = err.read().decode(errors="replace")
ssh.close()
if e.strip():
    raise SystemExit("ERR: " + e)

rows = list(csv.reader(io.StringIO(text)))
header, users = rows[0], rows[1:]
widths = [min(max(len(r[k]) for r in rows), 34) for k in range(len(header))]
for r in rows:
    print("  ".join(v[:34].ljust(w) for v, w in zip(r, widths)))

path = os.path.join(ROOT, "scratch", f"users_{datetime.now():%Y-%m-%d}.csv")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: opens cleanly in Excel
    csv.writer(f).writerows(rows)
admins = sum(1 for r in users if r[header.index("is_admin")] in ("1", "True"))
print(f"\n{len(users)} users ({admins} admin). Saved to {path}")
