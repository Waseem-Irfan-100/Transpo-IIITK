"""CLI: python -m app.export_excel [out.xlsx] [--db sqlite:///path]  -> regenerates every sheet from the database."""
import argparse
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .database import engine as default_engine
from .services.excel_exporter import ExcelExporter
from .services.excel_importer import ROOT

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=os.path.join(ROOT, "data", "db_export", "transpo_database_regenerated.xlsx"))
    ap.add_argument("--db")
    a = ap.parse_args()
    eng = create_engine(a.db, connect_args={"check_same_thread": False}) if a.db else default_engine
    with sessionmaker(bind=eng)() as db:
        stats = ExcelExporter(os.path.join(ROOT, "reports", "needs_input.csv")).export(db, a.out)
    print(stats, "->", a.out)
