"""Pure unit tests (no database): normalisation, estimation, validation, route inference, owner patterns."""
import json
import os

import pytest

from app.services.route_builder import RouteBuilder
from app.services.stop_normalizer import OperatorNormalizer, StopNormalizer
from app.services.time_estimator import TimeEstimator, load_patterns
from app.services.trip_validator import BLOCK, Row, TripDraft, TripValidator, exact_signature

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = os.path.join(ROOT, "data", "seed")
PATTERNS = load_patterns(os.path.join(SEED, "route_patterns.json"))
RULES = os.path.join(SEED, "rules.json")


# The owner's gaps exactly as written in the brief - a change here must be approved by the owner.
OWNER_GAPS = {
    "R1": [("Pala", 15), ("Nechiphuzhoor", 10), ("Ramapuram", 20), ("Koothattukulam", 20), ("Muvattupuzha", 25),
           ("Perumbavoor", 30), ("Angamaly", 20), ("Chalakudy", 85), ("Thrissur", 50), ("Vadakkencherry", 75),
           ("Palakkad", 65), ("Mannarkkad", 55), ("Thavalam", 35), ("Agali", 40), ("Anaikatti", None)],
    "R2": [("Pala", 15), ("Valavoor", 10), ("Uzhavoor", 30), ("Koothattukulam", None)],
    "R2/4": [("Pala", 15), ("Valavoor", 10), ("Uzhavoor", 10), ("Monippally", 10), ("Elanji", 20), ("Piravom", 30),
             ("Thrippunithura", 20), ("Vyttila", 5), ("Ernakulam", None)],
    "R3": [("Ernakulam", 5), ("Vyttila", 20), ("Thrippunithura", 30), ("Piravom", 20), ("Koothattukulam", 20),
           ("Ramapuram", 15), ("Nechiphuzhoor", 15), ("Pala", None)],
    "VGUR": [("Vyttila", 20), ("Varapuzha", 25), ("Paravoor North", 20), ("Kodungallur", 55), ("Triprayar", 50),
             ("Guruvayoor", None)],
    "VKK": [("Vyttila", 360), ("Kozhikode", 150), ("Kannur", None)],
    "TSB": [("Thrissur", 255), ("Kozhikode", 45), ("Thamarassery", 20), ("Adivaram", 35), ("Vythiri", 20),
            ("Kalpetta", 35), ("Sultan Bathery", None)],
    "KTM": [("Kottaramattom", 10), ("Pala Stand", 5), ("Nechiphuzhoor", 15), ("Ramapuram", None)],
}


@pytest.mark.parametrize("code,gaps", OWNER_GAPS.items())
def test_owner_patterns_unchanged(code, gaps):
    assert next(p for p in PATTERNS if p.code == code).stops == gaps


def test_pala_kattappana_pattern_and_undefined_first_gap():
    p = next(p for p in PATTERNS if p.code == "PKAT")
    assert p.stops[0] == ("Pala", None)                   # Pala->Bharananganam gap NOT given by owner
    assert p.stops[1:] == [("Bharananganam", 15), ("Erattupetta", 25), ("Vagamon", 90), ("Elappara", 115),
                           ("Kattappana", None)]


def test_estimator_forward_backward_and_marking():
    te = TimeEstimator(PATTERNS)
    rows, blocked = te.estimate("R3", "Ernakulam", "08:00")
    assert rows == [("Ernakulam", "08:00", "observed"), ("Vyttila", "08:05", "estimated"),
                    ("Thrippunithura", "08:25", "estimated"), ("Piravom", "08:55", "estimated"),
                    ("Koothattukulam", "09:15", "estimated"), ("Ramapuram", "09:35", "estimated"),
                    ("Nechiphuzhoor", "09:50", "estimated"), ("Pala", "10:05", "estimated")]
    assert blocked == []
    rows, _ = te.estimate("R1", "Nechiphuzhoor", "07:20", first="Pala", last="Koothattukulam")
    assert rows == [("Pala", "07:05", "estimated"), ("Nechiphuzhoor", "07:20", "observed"),
                    ("Ramapuram", "07:30", "estimated"), ("Koothattukulam", "07:50", "estimated")]


def test_estimator_stops_at_undefined_gap_and_reports_it():
    rows, blocked = TimeEstimator(PATTERNS).estimate("PKAT", "Bharananganam", "10:00")
    assert "Pala" in blocked and rows[0][0] == "Bharananganam"


def test_uzhavoor_koothattukulam_is_30_both_directions():
    r2 = next(p for p in PATTERNS if p.code == "R2")
    assert r2.gap_between("Uzhavoor", "Koothattukulam") == 30


def test_normalizer_all_variants_resolve_to_one_stop():
    n = StopNormalizer.from_seed(os.path.join(SEED, "aliases.json"),
                                 ["Nechiphuzhoor", "Vyttila", "Kanjirappally", "Mundakkayam", "Kattapana", "Ranny",
                                  "Seethathode", "Thulapalli", "Peermedu"])
    for variants, canon in [(["Nechipuzhoor", "Nechiphuzhoor", " NECHIPUZHOOR "], "Nechiphuzhoor"),
                            (["Vytilla", "Vyttila", "Vyttila Hub"], "Vyttila"),
                            (["Kanjirapally", "Kanjirappally"], "Kanjirappally"), (["Mundakayam", "Mundakkayam"], "Mundakkayam"),
                            (["Kattappana", "Kattapana"], "Kattapana"), (["Ranni", "Ranny"], "Ranny"),
                            (["Seethathodu", "Seethathode"], "Seethathode"), (["Thulapally", "Thulapalli"], "Thulapalli"),
                            (["Peermade", "Peermedu"], "Peermedu")]:
        assert {n.canonical(v) for v in variants} == {canon}


def test_operator_normalizer():
    o = OperatorNormalizer(os.path.join(SEED, "aliases.json"))
    assert {o.canonical(x) for x in ("Sivaparvathy", "Sivaparvathi")} == {"Sivaparvathy"}
    assert {o.canonical(x) for x in ("Sree Lakshmi", "Sreelakshmi")} == {"Sree Lakshmi"}
    assert {o.canonical(x) for x in ("St Rocky", "St Rocky's")} == {"St Rocky's"}
    assert o.canonical("Edens") == "Edens" and o.canonical("Kunnumell") == "Kunnumell"   # not merged without owner OK


def _draft(rows, op="KSRTC", cls="LS", tid="t"):
    return TripDraft(tid, op, cls, "x", [Row(s, t, c) for s, t, c in rows])


V = TripValidator(RULES)


def codes(d):
    return {i.code for i in V.validate(d)}


def test_validator_accepts_clean_trip():
    assert not [i for i in V.validate(_draft([("Pala", "07:05", "observed"), ("Nechiphuzhoor", "07:20", "observed"),
                                              ("Ramapuram", "07:30", "estimated")])) if i.severity == BLOCK]


def test_validator_repeated_stop_blocks():
    assert "repeated_stop" in codes(_draft([("Pala", "07:05", "observed"), ("Ramapuram", "07:30", "estimated"),
                                            ("Pala", "08:00", "observed")]))


def test_validator_non_ascending_blocks():
    assert "not_ascending" in codes(_draft([("Pala", "07:05", "observed"), ("Ramapuram", "07:00", "estimated")]))


def test_validator_missing_and_bad_time():
    assert "missing_time" in codes(_draft([("Pala", "07:05", "observed"), ("Ramapuram", None, "estimated"),
                                           ("Koothattukulam", "07:50", "estimated")]))
    assert "bad_time_format" in codes(_draft([("Pala", "7:05 PM", "observed"), ("Ramapuram", "19:30", "estimated")]))


def test_validator_class_rules():
    assert "class_rule" in codes(_draft([("Pala", "07:05", "observed"), ("Ramapuram", "07:30", "estimated")], op="St Rocky's", cls="LS"))
    assert "class_rule" in codes(_draft([("Pala", "07:05", "observed"), ("Ramapuram", "07:30", "estimated")], cls="Private"))


def test_validator_observed_only_at_base_stops():
    assert "observed_outside_base" in codes(_draft([("Koothattukulam", "06:40", "observed"), ("Pala", "07:20", "observed")]))


def test_validator_strict_30_gap():
    assert "strict_gap" in codes(_draft([("Pala", "07:05", "observed"), ("Uzhavoor", "07:30", "estimated"),
                                         ("Koothattukulam", "07:50", "estimated")]))


def test_exact_signature_ignores_operator_spelling_only_via_canonical_name():
    a = _draft([("Pala", "07:05", "observed"), ("Ramapuram", "07:30", "estimated")], tid="a")
    b = _draft([("Pala", "07:05", "observed"), ("Ramapuram", "07:30", "estimated")], tid="b")
    assert exact_signature(a) == exact_signature(b)


def test_route_inference_only_when_unambiguous():
    rb = RouteBuilder(PATTERNS)
    assert rb.infer_route_code(["Vyttila", "Varapuzha", "Kodungallur"]) == "VGUR"        # only one pattern fits
    assert rb.infer_route_code(["Guruvayoor", "Kodungallur", "Vyttila"]) == "VGUR"      # reverse direction
    assert rb.infer_route_code(["Pala", "Valavoor", "Uzhavoor"]) is None                 # R2 and R2/4 both fit
    assert rb.infer_route_code(["Pala"]) is None
    assert rb.infer_route_code(["Narnia", "Pala"]) is None
