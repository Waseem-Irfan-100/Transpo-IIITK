"""CLI: python -m app.import_trips <path/to/transpo_database.xlsx> [--db sqlite:///path] [--reports DIR]

Loads Stops/Routes/Trips/StopTimes/Fares into the database used by the API (backend/transpo2.db by default).
"""
import argparse
import os
import sys

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .database import engine as default_engine
from .db_migrate import ensure_schema
from .services.excel_importer import ExcelImporter, ROOT


def run(xlsx: str, engine=None, reports: str = None):
    engine = engine or default_engine
    ensure_schema(engine)
    Session = sessionmaker(bind=engine)
    with Session() as db:
        return ExcelImporter(reports_dir=reports).run(xlsx, db)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx")
    ap.add_argument("--db", help="SQLAlchemy URL (default: app database)")
    ap.add_argument("--reports", default=os.path.join(ROOT, "reports"))
    a = ap.parse_args()
    eng = create_engine(a.db, connect_args={"check_same_thread": False}) if a.db else None
    rep = run(a.xlsx, eng, a.reports)
    for k, v in rep.counts.items():
        print(f"{k:40s} {v}")
    print("reports written to", a.reports)
