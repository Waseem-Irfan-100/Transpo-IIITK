"""READ-ONLY: find out how the transpo VM serves the frontend. Changes nothing on the server.
Asks for the SSH password; nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\probe_web_serving_2026-10-22.py
"""
import getpass

import paramiko

HOST, USER = "10.10.0.107", "transpo"

CHECKS = [
    "ss -ltnp 2>/dev/null | grep LISTEN",
    "ls /etc/nginx/sites-enabled /etc/nginx/conf.d /etc/apache2/sites-enabled /etc/caddy 2>&1",
    "grep -rhE '^\\s*(root|alias|proxy_pass|server_name|reverse_proxy|DocumentRoot)\\b' "
    "/etc/nginx /etc/apache2/sites-enabled /etc/caddy 2>/dev/null | sort -u",
    "systemctl list-units --type=service --state=running --no-pager 2>/dev/null | grep -viE 'systemd|dbus|ssh|cron|getty|udev|journal|polkit|snap|network|rsyslog|unattended|multipathd|ModemManager|accounts|fwupd|irqbalance|packagekit|udisks'",
    "systemctl cat transpo-backend 2>/dev/null | grep -E 'ExecStart|WorkingDirectory|Environment'",
    "grep -nE 'StaticFiles|FileResponse|dist|mount\\(' /home/transpo/app/backend/app/main.py | head -n 20",
    "command -v pm2 >/dev/null && pm2 list; docker ps 2>/dev/null",
    "find /home/transpo /var/www /srv /opt -maxdepth 5 -name index.html -path '*dist*' -not -path '*node_modules*' "
    "-printf '%TY-%Tm-%Td %TH:%TM  %p\\n' 2>/dev/null | sort",
    "ls -la /home/transpo/app/web/dist 2>&1 | head -n 8",
    "for p in 80 443 3000 4173 5173 8000 8080; do printf \"port $p: \"; "
    "curl -sk -m 3 -o /dev/null -w '%{http_code} %{content_type}\\n' http://127.0.0.1:$p/ || echo none; done",
    "curl -s -m 3 http://127.0.0.1:8000/ | head -c 300; echo",
]

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=getpass.getpass(f"SSH password for {USER}@{HOST}: "))
for cmd in CHECKS:
    print(f"\n>>> {cmd}")
    _, out, err = ssh.exec_command(cmd)
    out.channel.recv_exit_status()
    print(out.read().decode(errors="replace"), end="")
    e = err.read().decode(errors="replace")
    if e.strip():
        print("ERR:", e)
ssh.close()
print("\nDONE - nothing was changed. Send this whole output to Claude.")
