"""Excel regenerated from the DB must re-import to the identical database (sheets can never disagree)."""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.db_migrate import ensure_schema
from app.services.excel_exporter import ExcelExporter
from app.services.excel_importer import ExcelImporter


def dump(engine):
    with engine.connect() as c:
        times = c.execute(text("SELECT t.id, t.operator, t.bus_class, t.runs_weekends, s.name, st.seq, st.time, st.confidence "
                               "FROM stop_times st JOIN trips t ON t.id=st.trip_id JOIN stops s ON s.id=st.stop_id "
                               "ORDER BY t.id, st.seq")).all()
        stops = c.execute(text("SELECT name, lat, lon FROM stops ORDER BY name")).all()
        routes = c.execute(text("SELECT r.code, rs.seq, s.name, rs.offset_min_from_prev FROM route_stops rs "
                                "JOIN routes r ON r.id=rs.route_id JOIN stops s ON s.id=rs.stop_id ORDER BY r.code, rs.seq")).all()
        fares = c.execute(text("SELECT a.name, b.name, f.bus_class, f.amount FROM fares f JOIN stops a ON a.id=f.from_stop_id "
                               "JOIN stops b ON b.id=f.to_stop_id ORDER BY 1,2,3")).all()
    return times, stops, routes, fares


def test_export_then_import_is_identical(engine, db, tmp_path):
    out = tmp_path / "regen.xlsx"
    stats = ExcelExporter().export(db, str(out))
    assert stats["trips"] > 0
    eng2 = create_engine(f"sqlite:///{tmp_path / 'again.db'}", connect_args={"check_same_thread": False})
    ensure_schema(eng2)
    with sessionmaker(bind=eng2)() as d2:
        ExcelImporter().run(str(out), d2)
    assert dump(engine) == dump(eng2)


def test_import_is_idempotent(engine, db):
    before = dump(engine)
    import os
    from conftest import XLSX
    ExcelImporter().run(XLSX, db)
    assert dump(engine) == before
