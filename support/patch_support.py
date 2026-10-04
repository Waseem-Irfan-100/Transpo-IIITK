"""
Adds the Support modal to Dashboard.jsx (opens from the existing "Support" item in the profile menu).
Usage (repo root):  python scripts/patch_support.py web/src/components/Dashboard.jsx
Every edit must match exactly once, otherwise nothing is written. A .bak copy is kept.
"""
import re, sys, shutil
path = sys.argv[1]
raw = open(path, encoding="utf-8", newline="").read()
crlf = "\r\n" in raw
src = raw.replace("\r\n", "\n")
edits = []
def E(name, pat, repl): edits.append((name, re.compile(pat, re.S), repl))

E("import", r'import "\./Dashboard\.css";', 'import "./Dashboard.css";\nimport SupportModal from "./SupportModal";')
E("dropdown prop", r'function ProfileDropdown\(\{ user, isDark, toggleDark, onLogout, onClose, onProfileClick \}\)',
  'function ProfileDropdown({ user, isDark, toggleDark, onLogout, onClose, onProfileClick, onSupportClick })')
E("support button",
  r'<button className="untitled-dropdown-item" onClick=\{\(e\) => e\.stopPropagation\(\)\}>\s*<HelpCircle',
  '<button className="untitled-dropdown-item" onClick={(e) => { e.stopPropagation(); onSupportClick && onSupportClick(e); }}>\n          <HelpCircle')
E("state", r'(const \[showLogoutMenu, setShowLogoutMenu\] = useState\(false\);)',
  r'\1\n  const [showSupport, setShowSupport] = useState(false);')
E("pass prop", r'<ProfileDropdown\s+user=\{user\}',
  '<ProfileDropdown\n                        onSupportClick={(e) => { e.stopPropagation(); setShowLogoutMenu(false); setShowSupport(true); }}\n                        user={user}')
E("render modal", r'\{/\* ── Auth Modal ── \*/\}',
  '{showSupport && <SupportModal onClose={() => setShowSupport(false)} />}\n\n          {/* ── Auth Modal ── */}')

out = src
for name, rx, repl in edits:
    n = len(rx.findall(out))
    if n != 1: sys.exit(f"ABORTED, nothing written: '{name}' matched {n} times (expected 1).")
    out = rx.sub(lambda m, r=repl: m.expand(r) if "\\1" in r else r, out, count=1)
shutil.copyfile(path, path + ".bak")
open(path, "w", encoding="utf-8", newline="").write(out.replace("\n", "\r\n") if crlf else out)
print(f"patched {len(edits)} places. Backup: {path}.bak")
