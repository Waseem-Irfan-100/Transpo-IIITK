"""Shared fixtures. Builds a throw-away SQLite DB from the REAL Excel + seed files via the real importer,
then serves the real routers against it. Nothing is mocked.

    pip install -r backend/requirements-dev.txt
    pytest tests            (from the repo root)

Override the workbook with:  set TRANSPO_XLSX=path\\to\\transpo_database.xlsx
"""
import os
import sys

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

XLSX = os.environ.get("TRANSPO_XLSX", os.path.join(ROOT, "data", "db_export", "transpo_database.xlsx"))


@pytest.fixture(scope="session")
def report_and_engine(tmp_path_factory):
    from app.db_migrate import ensure_schema
    from app.services.excel_importer import ExcelImporter

    path = tmp_path_factory.mktemp("db") / "test.db"
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    ensure_schema(engine)
    with sessionmaker(bind=engine)() as db:
        rep = ExcelImporter().run(XLSX, db)
    return rep, engine


@pytest.fixture(scope="session")
def report(report_and_engine):
    return report_and_engine[0]


@pytest.fixture(scope="session")
def engine(report_and_engine):
    return report_and_engine[1]


@pytest.fixture()
def db(engine):
    with sessionmaker(bind=engine)() as s:
        yield s


@pytest.fixture(scope="session")
def client(engine):
    from app.api import ALL_ROUTERS
    from app.database import get_db

    app = FastAPI()
    for r in ALL_ROUTERS:
        app.include_router(r)
    Session = sessionmaker(bind=engine)

    def _db():
        s = Session()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _db
    return TestClient(app)
