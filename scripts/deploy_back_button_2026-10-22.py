"""Deploy the Back-button navigation change (web/src) to the transpo VM and rebuild the frontend there.

Safety:
  * each server file must equal the local file with this change undone, so no server-only edits are overwritten;
  * web/src and web/dist are backed up first;
  * the new build goes to dist.new and only replaces dist if the build succeeds.
Asks for the SSH password; nothing is stored.

    backend\\venv\\Scripts\\python.exe scripts\\deploy_back_button_2026-10-22.py           # deploy
    backend\\venv\\Scripts\\python.exe scripts\\deploy_back_button_2026-10-22.py --check   # local check only
"""
import getpass
import os
import re
import sys
from datetime import datetime

HOST, USER = "10.10.0.107", "transpo"
APP = "/home/transpo/app"
WEB = f"{APP}/web"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW_FILE = "web/src/navHistory.js"

# (text now in the local file, text before this change)
NAV = '\nimport { useBackClose } from "../navHistory";'
CHANGES = {
    "web/src/components/Dashboard.jsx": [
        ('import SupportModal from "./SupportModal";\nimport { onBack, pushEntry, replaceEntry, useBackClose } from "../navHistory";\n',
         'import SupportModal from "./SupportModal";\n'),
        ('  const [errorText, setErrorText] = useState("");\n  useBackClose(true, onClose);\n',
         '  const [errorText, setErrorText] = useState("");\n'),
        ('  const [routeMapLoading, setRouteMapLoading] = useState(false);\n'
         '  useBackClose(showStarPanel, () => setShowStarPanel(false));\n'
         '  useBackClose(showRouteMap, () => setShowRouteMap(false));\n',
         '  const [routeMapLoading, setRouteMapLoading] = useState(false);\n'),
        ('  const [search, setSearch] = useState("");\n  useBackClose(isOpen, () => setIsOpen(false));\n',
         '  const [search, setSearch] = useState("");\n'),
        ('onClick={goBackToSearch}', 'onClick={() => setBusView("base")}'),
        # The history block inserted before the list-scroll effect.
        (re.compile(r"  // ── Browser history: every section.*?\n(?=  useEffect\(\(\) => \{\n    if \(listRef\.current\))", re.S), ""),
    ],
    "web/src/components/TermsModal.jsx": [
        ('import "./TermsModal.css";' + NAV, 'import "./TermsModal.css";'),
        ('  useBackClose(isOpen, onClose);\n  if (!isOpen) return null;', '  if (!isOpen) return null;'),
    ],
    "web/src/components/SupportModal.jsx": [
        ('import "./Profile.css";' + NAV, 'import "./Profile.css";'),
        ('  const [issueError, setIssueError] = useState("");\n  useBackClose(true, onClose);\n',
         '  const [issueError, setIssueError] = useState("");\n'),
    ],
    "web/src/components/AuthModal.jsx": [
        ('import TermsModal from "./TermsModal";' + NAV, 'import TermsModal from "./TermsModal";'),
        ('  const [showTerms, setShowTerms] = useState(false);\n  useBackClose(isOpen, onClose);\n',
         '  const [showTerms, setShowTerms] = useState(false);\n'),
    ],
    "web/src/components/SupportCarousel.jsx": [
        ('import "./SupportCarousel.css";' + NAV, 'import "./SupportCarousel.css";'),
        ('function PhonePicker({ c, onClose }) {\n  useBackClose(true, onClose);\n', 'function PhonePicker({ c, onClose }) {\n'),
    ],
    "web/src/components/CommunitySection.jsx": [
        ('import { useState, useEffect, useRef } from "react";' + NAV, 'import { useState, useEffect, useRef } from "react";'),
        ('  useBackClose(showPoolForm, () => setShowPoolForm(false));\n'
         '  useBackClose(showPrivacyConfirm, () => setShowPrivacyConfirm(false));\n', ''),
    ],
    "web/src/components/AutoCabSection.jsx": [
        ('import { useState, useEffect } from "react";\nimport { useBackClose, useHistoryState } from "../navHistory";',
         'import { useState, useEffect } from "react";'),
        ('useHistoryState("autoTab", "directory")', 'useState("directory")'),
        ('useHistoryState("cabTab", "directory")', 'useState("directory")'),
        ('  // Form first: when both close together its entry (on top) must be dropped first.\n'
         '  useBackClose(showFareForm, () => setShowFareForm(false));\n'
         '  useBackClose(showFareDirectory, () => setShowFareDirectory(false));\n', ''),
    ],
    "web/src/components/Profile.jsx": [
        ('import { useState, useEffect, useCallback } from "react";\nimport { useHistoryState } from "../navHistory";',
         'import { useState, useEffect, useCallback } from "react";'),
        ('useHistoryState("profileTab", "overview")', 'useState("overview")'),
    ],
}

norm = lambda s: s.replace("\r\n", "\n")


def read_local(rel):
    with open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as f:
        return norm(f.read())


def undo(rel, text):
    for new, old in CHANGES[rel]:
        if isinstance(new, re.Pattern):
            text, n = new.subn(old, text)
        else:
            n = text.count(new)
            text = text.replace(new, old)
        if n != 1:
            sys.exit(f"{rel}: expected the change once, found it {n} times - aborting, nothing touched.")
    if "navHistory" in text or "useBackClose" in text or "useHistoryState" in text or "goBackToSearch" in text:
        sys.exit(f"{rel}: leftover navigation code after undo - aborting, nothing touched.")
    return text


local = {rel: read_local(rel) for rel in CHANGES}
before = {rel: undo(rel, text) for rel, text in local.items()}
local[NEW_FILE] = read_local(NEW_FILE)

# These three are older on the server (no roll_number -> email switch, which needs a backend update).
# For them, upload the server's own copy plus only this change, built from scratch/:
#   server_src_2026-10-22/  the server copies fetched on 2026-10-22
#   merged_2026-10-22/      those copies with only the Back-button change applied
for rel in ["web/src/components/Dashboard.jsx", "web/src/components/CommunitySection.jsx", "web/src/components/Profile.jsx"]:
    name = rel.split("/")[-1]
    before[rel] = read_local(f"scratch/server_src_2026-10-22/{name}")
    local[rel] = read_local(f"scratch/merged_2026-10-22/{name}")
    if undo(rel, local[rel]) != before[rel]:
        sys.exit(f"{rel}: merged file is not the server copy plus this change - aborting, nothing touched.")
print(f"Local check OK: {len(CHANGES)} changed files + {NEW_FILE}.")
if "--check" in sys.argv:
    sys.exit(0)

import paramiko  # noqa: E402  (only needed for the real deploy)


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
sftp = ssh.open_sftp()

# 1. Read-only checks: build tools, where the site is served from, and the server's copies.
if run(ssh, f"cd {WEB} && command -v node && node -v && test -d node_modules && echo node_modules-ok")[0] != 0:
    sys.exit("Node or web/node_modules missing on the server - nothing changed. Send this output to Claude.")
# -R: sites-enabled/default is a symlink, which -r does not follow.
_, served = run(ssh, "grep -RhE '^\\s*(root|alias)\\s' /etc/nginx/sites-enabled /etc/nginx/conf.d 2>/dev/null")
if f"{WEB}/dist" not in served:
    sys.exit(f"Could not confirm the site is served from {WEB}/dist - nothing changed. Send this output to Claude.")

clean = True
for rel, old in before.items():
    with sftp.open(f"{APP}/{rel}", "r") as f:
        remote = norm(f.read().decode("utf-8"))
    if remote == local[rel]:
        print(f"{rel}: server already has this change")
    elif remote != old:
        print(f"{rel}: DIFFERS from the version this change was made on")
        clean = False
try:
    sftp.stat(f"{APP}/{NEW_FILE}")
    print(f"{NEW_FILE}: already on the server (will be replaced)")
except FileNotFoundError:
    pass
if not clean:
    sys.exit("Server files have other edits - NOT uploading. Send this output to Claude.")

if input("\nChecks passed. Type 'yes' to upload, rebuild and go live: ").strip().lower() != "yes":
    sys.exit("Cancelled - nothing changed.")

# 2. Back up, upload, build next to the live build.
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
src_bak, dist_bak = f"{WEB}/src.bak-{stamp}", f"{WEB}/dist.bak-{stamp}"
if run(ssh, f"cp -a {WEB}/src {src_bak} && cp -a {WEB}/dist {dist_bak}")[0] != 0:
    sys.exit("Backup failed - nothing changed.")
for rel, text in local.items():
    with sftp.open(f"{APP}/{rel}", "w") as f:
        f.write(text.encode("utf-8"))
print("Uploaded source files.")
sftp.close()

status, _ = run(ssh, f"cd {WEB} && rm -rf dist.new && node node_modules/vite/bin/vite.js build --outDir dist.new --emptyOutDir 2>&1 | tail -n 15; test -f dist.new/index.html")
if status != 0:
    run(ssh, f"rm -rf {WEB}/src && cp -a {src_bak} {WEB}/src && rm -rf {WEB}/dist.new")
    sys.exit("Build FAILED - source restored, live site unchanged. Send this output to Claude.")

# 3. Swap the new build in.
if run(ssh, f"cd {WEB} && rm -rf dist && mv dist.new dist && ls dist/assets | head")[0] != 0:
    run(ssh, f"rm -rf {WEB}/dist && cp -a {dist_bak} {WEB}/dist")
    sys.exit("Swap failed - previous build restored. Send this output to Claude.")
run(ssh, "curl -s http://127.0.0.1/ | grep -oE 'assets/index-[^\"]+\\.js' | head -n 1")

print("\nDONE - new frontend is live. Close and reopen the app on your phone to load it.")
print(f"To undo: rm -rf {WEB}/dist {WEB}/src && cp -a {dist_bak} {WEB}/dist && cp -a {src_bak} {WEB}/src")
ssh.close()
