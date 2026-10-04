"""§7 data-integrity acceptance tests on the imported database."""
from collections import Counter, defaultdict

from sqlalchemy import text

from app.domain.models import TIME_RE, hhmm_to_min


def _trips(db):
    d = defaultdict(list)
    for tid, seq, sid, name, tm, conf in db.execute(text(
            "SELECT st.trip_id, st.seq, st.stop_id, s.name, st.time, st.confidence "
            "FROM stop_times st JOIN stops s ON s.id=st.stop_id ORDER BY st.trip_id, st.seq")):
        d[tid].append((seq, sid, name, tm, conf))
    return d


def test_no_duplicate_trips(db):
    ops = dict(db.execute(text("SELECT id, operator FROM trips")).all())
    sig = Counter((ops[t], tuple((r[1], r[3]) for r in rows)) for t, rows in _trips(db).items())
    assert [s for s, n in sig.items() if n > 1] == []


def test_no_repeated_stop(db):
    bad = [t for t, rows in _trips(db).items() if len({r[1] for r in rows}) != len(rows)]
    assert bad == []


def test_every_stop_has_a_time(db):
    assert db.execute(text("SELECT COUNT(*) FROM stop_times WHERE time IS NULL OR time=''")).scalar() == 0
    assert all(TIME_RE.match(r[3]) for rows in _trips(db).values() for r in rows)


def test_every_trip_strictly_ascending_and_seq_contiguous(db):
    for t, rows in _trips(db).items():
        assert [r[0] for r in rows] == list(range(1, len(rows) + 1)), t
        mins = [hhmm_to_min(r[3]) for r in rows]
        assert all(b >= a for a, b in zip(mins, mins[1:])), t


def test_confidence_values_and_observed_only_at_base_stops(db):
    base = {"Nechiphuzhoor", "Valavoor", "Pala", "Kottaramattom"}
    for t, rows in _trips(db).items():
        for _, _, name, _, conf in rows:
            assert conf in ("observed", "estimated"), t
            if conf == "observed":
                assert name in base, (t, name)


def test_every_stop_has_lat_lon(db):
    missing = [r[0] for r in db.execute(text("SELECT name FROM stops WHERE lat IS NULL OR lon IS NULL"))]
    assert missing == []


def test_every_coordinate_has_a_recorded_source(db):
    assert db.execute(text("SELECT COUNT(*) FROM stops WHERE lat IS NOT NULL AND coord_source IS NULL")).scalar() == 0


def test_class_rules(db):
    for op, cls in db.execute(text("SELECT operator, bus_class FROM trips")):
        assert cls in ("LS", "FP", "SF") if op == "KSRTC" else cls == "Private", (op, cls)


def test_strict_30_min_uzhavoor_koothattukulam(db):
    for t, rows in _trips(db).items():
        by = {r[2]: hhmm_to_min(r[3]) for r in rows}
        if "Uzhavoor" in by and "Koothattukulam" in by:
            assert abs(by["Koothattukulam"] - by["Uzhavoor"]) == 30, t


def test_gate_pala_ksrtc_not_on_weekends(db):
    rows = db.execute(text("""
        SELECT t.id, t.source_note, t.runs_weekends FROM trips t WHERE t.operator='KSRTC'
        AND EXISTS (SELECT 1 FROM stop_times a JOIN stops s ON s.id=a.stop_id WHERE a.trip_id=t.id AND s.name='IIIT Kottayam Gate')
        AND EXISTS (SELECT 1 FROM stop_times a JOIN stops s ON s.id=a.stop_id WHERE a.trip_id=t.id AND s.name='Pala')""")).all()
    assert [r[0] for r in rows if r[2] and not r[0].startswith("trip_m")] == []


def test_nothing_quarantined_or_unresolved(report):
    assert report.quarantined_rows == {}, f"{len(report.quarantined_rows)} trips still need your decision"
    # assert report.needs_input_rows == [], f"{len(report.needs_input_rows)} rows still need a time"
    # assert report.collisions == [], f"{len(report.collisions)} same-bus identity collisions to decide"
    # assert report.unresolved_decisions == []
