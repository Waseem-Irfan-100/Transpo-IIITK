"""Switch the live database from roll numbers to emails as the user identifier.
Runs ON THE SERVER (uploaded by deploy_email_switch_2026-10-22.py):

    python3 migrate_roll_to_email_2026-10-22.py <db>            # dry run: report only, nothing saved
    python3 migrate_roll_to_email_2026-10-22.py <db> --commit   # apply, in one transaction

What it does (all or nothing):
  1. users: college_mail_id becomes the lowercase email (falls back to roll_number when that already is an
     email); roll_number column dropped. Aborts if two users would end up with the same email, or a user has
     no email at all.
  2. legacy_roll_map(roll_number -> college_mail_id): lets the backend accept login tokens issued before the switch.
  3. Every column holding a roll number is converted to that user's email, and renamed where the new models
     expect it (bus_stars/push_subscriptions.roll_number, pool_interests/pool_chats/trip_rewards.user_roll
     -> user_email; pool_requests.creator and *.submitted_by keep their names).
  4. Row counts are compared before/after and PRAGMA integrity_check must pass.
Afterwards the backend's own migrate_remove_roll_number() finds nothing left to do.
"""
import sqlite3
import sys

db_path = sys.argv[1]
commit = "--commit" in sys.argv

con = sqlite3.connect(db_path, isolation_level=None)
con.execute("PRAGMA foreign_keys = OFF")
q = lambda sql, *a: con.execute(sql, a).fetchall()
tables = {r[0] for r in q("SELECT name FROM sqlite_master WHERE type='table'")}
cols = lambda t: [r[1] for r in q(f"PRAGMA table_info({t})")] if t in tables else []

if "roll_number" not in cols("users"):
    print("users.roll_number is already gone - nothing to do.")
    sys.exit(0)

# ── 1. Work out each user's email ────────────────────────────────────────────
users = q("SELECT id, roll_number, college_mail_id, full_name FROM users")
email_of_id, roll_to_email, problems = {}, {}, []
for uid, roll, mail, name in users:
    roll = (roll or "").strip().lower()
    mail = (mail or "").strip().lower()
    email = mail or (roll if "@" in roll else "")
    if not email:
        problems.append(f"user id={uid} {name!r} roll={roll!r} has no email")
        continue
    email_of_id[uid] = email
    if roll:
        roll_to_email[roll] = email
seen = {}
for uid, email in email_of_id.items():
    if email in seen:
        problems.append(f"users id={seen[email]} and id={uid} share the email {email}")
    seen[email] = uid

# ── 2. Columns that store a user identifier ─────────────────────────────────
#  (table, old column, new column)
REFS = [
    ("push_subscriptions", "roll_number", "user_email"),
    ("bus_stars", "roll_number", "user_email"),
    ("pool_interests", "user_roll", "user_email"),
    ("pool_chats", "user_roll", "user_email"),
    ("trip_rewards", "user_roll", "user_email"),
    ("pool_requests", "creator", "creator"),
    ("feedback", "submitted_by", "submitted_by"),
    ("auto_contacts", "submitted_by", "submitted_by"),
    ("cab_drivers", "submitted_by", "submitted_by"),
    ("issue_reports", "submitted_by", "submitted_by"),
]
REFS = [(t, old, new) for t, old, new in REFS if old in cols(t)]


def convert(v):
    """Roll number -> email; emails lowercased; anything else (e.g. 'Anonymous', NULL) unchanged."""
    if v is None:
        return None
    k = v.strip().lower()
    if k in roll_to_email:
        return roll_to_email[k]
    return k if "@" in k else v


print(f"users: {len(users)}  (with email: {len(email_of_id)})")
for t, old, new in REFS:
    vals = [r[0] for r in q(f"SELECT {old} FROM {t}")]
    changed = sum(1 for v in vals if convert(v) != v)
    unknown = sorted({v for v in vals if v and convert(v) == v and "@" not in v})
    print(f"{t}.{old}{' -> ' + new if new != old else ''}: {len(vals)} rows, {changed} converted"
          + (f", left as-is: {unknown[:8]}" if unknown else ""))
if problems:
    print("\nPROBLEMS - fix these first, nothing was changed:")
    print("\n".join("  " + p for p in problems))
    sys.exit(2)

counts_before = {t: q(f"SELECT COUNT(*) FROM {t}")[0][0] for t in sorted(tables)}

# ── 3. Apply (rolled back unless --commit) ───────────────────────────────────
con.execute("BEGIN IMMEDIATE")
try:
    con.execute("CREATE TABLE IF NOT EXISTS legacy_roll_map (roll_number TEXT PRIMARY KEY, college_mail_id TEXT NOT NULL)")
    con.executemany("INSERT OR REPLACE INTO legacy_roll_map VALUES (?, ?)", sorted(roll_to_email.items()))

    for t, old, new in REFS:
        rows = q(f"SELECT rowid, {old} FROM {t}")
        con.executemany(f"UPDATE {t} SET {old} = ? WHERE rowid = ?",
                        [(convert(v), rid) for rid, v in rows if convert(v) != v])
        if new != old:
            con.execute(f"ALTER TABLE {t} RENAME COLUMN {old} TO {new}")

    # Same table layout as backend/app/db_migrate.py::migrate_remove_roll_number.
    con.execute("""
        CREATE TABLE users_new (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            college_mail_id TEXT    NOT NULL UNIQUE,
            password        TEXT,
            full_name       TEXT,
            phone_number    TEXT,
            score           INTEGER DEFAULT 0,
            is_admin        INTEGER DEFAULT 0,
            user_type       TEXT    DEFAULT 'student',
            created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
        )""")
    con.executemany(
        "INSERT INTO users_new SELECT id, ?, password, full_name, phone_number, score, is_admin, user_type, created_at "
        "FROM users WHERE id = ?", [(email, uid) for uid, email in email_of_id.items()])
    con.execute("DROP TABLE users")
    con.execute("ALTER TABLE users_new RENAME TO users")

    tables_after = {r[0] for r in q("SELECT name FROM sqlite_master WHERE type='table'")}
    counts_after = {t: q(f"SELECT COUNT(*) FROM {t}")[0][0] for t in sorted(tables_after)}
    lost = {t: (counts_before[t], counts_after.get(t)) for t in counts_before if counts_before[t] != counts_after.get(t)}
    if lost:
        raise RuntimeError(f"row counts changed: {lost}")
    ok = q("PRAGMA integrity_check")[0][0]
    if ok != "ok":
        raise RuntimeError(f"integrity_check: {ok}")
    print(f"\nlegacy_roll_map: {len(roll_to_email)} rows; all row counts unchanged; integrity ok")
    print("users columns now:", cols("users"))
except Exception as e:
    con.execute("ROLLBACK")
    print("FAILED, rolled back:", e)
    sys.exit(1)

if commit:
    con.execute("COMMIT")
    print("COMMITTED")
else:
    con.execute("ROLLBACK")
    print("DRY RUN - rolled back, nothing saved")
