"""Safe, additive schema migration for the bus-timing engine and user model."""
from sqlalchemy import text

from .database import Base
from . import domain  # noqa: F401  (registers the new tables on Base)


def ensure_schema(engine):
    """The legacy `routes` table (different columns) is renamed to legacy_routes - never dropped."""
    with engine.begin() as c:
        cols = [r[1] for r in c.execute(text("PRAGMA table_info(routes)"))]
        if cols and "code" not in cols:
            c.execute(text("ALTER TABLE routes RENAME TO legacy_routes"))
    Base.metadata.create_all(bind=engine)


def _table_has_column(conn, table: str, column: str) -> bool:
    """Return True if `column` exists in `table`."""
    rows = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
    return any(r[1] == column for r in rows)


def _table_exists(conn, table: str) -> bool:
    """Return True if `table` exists in the database."""
    result = conn.execute(
        text("SELECT name FROM sqlite_master WHERE type='table' AND name=:t"),
        {"t": table}
    ).fetchone()
    return result is not None


def migrate_remove_roll_number(engine):
    """
    Migrate the database to remove roll_number from users and rename
    roll_number/user_roll columns in related tables to user_email.

    Safe to run multiple times (idempotent).
    """
    with engine.begin() as c:
        # ── users table ──────────────────────────────────────────────────────
        # Make college_mail_id NOT NULL and unique (it was already populated)
        # SQLite does not support DROP COLUMN before 3.35, so we use
        # the rename-copy-drop approach only if roll_number still exists.
        if _table_exists(c, "users") and _table_has_column(c, "users", "roll_number"):
            # 1. Create new users table without roll_number
            c.execute(text("""
                CREATE TABLE IF NOT EXISTS users_new (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    college_mail_id TEXT    NOT NULL UNIQUE,
                    password        TEXT,
                    full_name       TEXT,
                    phone_number    TEXT,
                    score           INTEGER DEFAULT 0,
                    is_admin        INTEGER DEFAULT 0,
                    user_type       TEXT    DEFAULT 'student',
                    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """))
            # 2. Copy rows — use college_mail_id; fall back to roll_number if email is null
            c.execute(text("""
                INSERT OR IGNORE INTO users_new
                    (id, college_mail_id, password, full_name, phone_number,
                     score, is_admin, user_type, created_at)
                SELECT  id,
                        COALESCE(NULLIF(college_mail_id, ''), roll_number),
                        password, full_name, phone_number,
                        score, is_admin, user_type, created_at
                FROM users
            """))
            # 3. Drop old, rename new
            c.execute(text("DROP TABLE users"))
            c.execute(text("ALTER TABLE users_new RENAME TO users"))

        # ── push_subscriptions: roll_number → user_email ──────────────────────
        if _table_exists(c, "push_subscriptions") and _table_has_column(c, "push_subscriptions", "roll_number"):
            try:
                c.execute(text("ALTER TABLE push_subscriptions RENAME COLUMN roll_number TO user_email"))
            except Exception:
                pass  # already renamed

        # ── bus_stars: roll_number → user_email ───────────────────────────────
        if _table_exists(c, "bus_stars") and _table_has_column(c, "bus_stars", "roll_number"):
            try:
                c.execute(text("ALTER TABLE bus_stars RENAME COLUMN roll_number TO user_email"))
            except Exception:
                pass

        # ── pool_interests: user_roll → user_email ────────────────────────────
        if _table_exists(c, "pool_interests") and _table_has_column(c, "pool_interests", "user_roll"):
            try:
                c.execute(text("ALTER TABLE pool_interests RENAME COLUMN user_roll TO user_email"))
            except Exception:
                pass

        # ── pool_chats: user_roll → user_email ───────────────────────────────
        if _table_exists(c, "pool_chats") and _table_has_column(c, "pool_chats", "user_roll"):
            try:
                c.execute(text("ALTER TABLE pool_chats RENAME COLUMN user_roll TO user_email"))
            except Exception:
                pass

        # ── trip_rewards: user_roll → user_email ─────────────────────────────
        if _table_exists(c, "trip_rewards") and _table_has_column(c, "trip_rewards", "user_roll"):
            try:
                c.execute(text("ALTER TABLE trip_rewards RENAME COLUMN user_roll TO user_email"))
            except Exception:
                pass
