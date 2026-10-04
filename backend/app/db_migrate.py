"""Safe, additive schema migration for the bus-timing engine."""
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
