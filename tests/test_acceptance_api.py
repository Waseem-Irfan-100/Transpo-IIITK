"""§7 spot checks + API contract. Runs the real routers against the imported DB."""
import itertools

import pytest


def search(client, a, b, **kw):
    r = client.get("/trips/search", params={"from_stop": a, "to_stop": b, **kw})
    assert r.status_code == 200, r.text
    return r.json()


def test_valavoor_to_gate_has_the_0900_0905_bus(client):
    hits = search(client, "Valavoor", "IIITK Gate")
    assert any(h["departs"] == "09:00" and h["arrives"] == "09:05" for h in hits), hits


def test_pala_0705_to_nechiphuzhoor_0720_trip_388(client):
    hits = search(client, "Pala", "Nechiphuzhoor")
    assert any(h["trip_id"] == "trip_388" and h["departs"] == "07:05" and h["arrives"] == "07:20" for h in hits)


def test_nechiphuzhoor_to_pala_matches_independent_sql_count(client, db):
    from sqlalchemy import text
    n = db.execute(text("""SELECT COUNT(DISTINCT a.trip_id) FROM stop_times a
        JOIN stop_times b ON b.trip_id=a.trip_id AND b.seq>a.seq
        JOIN stops sa ON sa.id=a.stop_id JOIN stops sb ON sb.id=b.stop_id
        WHERE sa.name='Nechiphuzhoor' AND sb.name='Pala'""")).scalar()
    assert len(search(client, "Nechiphuzhoor", "Pala")) == n
    assert len(search(client, "Nechipuzhoor", "Pala")) == n          # spelling variant resolves server-side


def test_intermediate_to_intermediate_ramapuram_to_vyttila(client):
    assert search(client, "Ramapuram", "Vyttila")


@pytest.mark.parametrize("variant", ["Vytilla", "Vyttila Hub", "vyttila", "VYTTILA "])
def test_vyttila_spellings_identical(client, variant):
    assert search(client, "Pala", variant) == search(client, "Pala", "Vyttila")


def test_ernakulam_search_shows_vyttila_ending_buses_as_nearby(client):
    hits = search(client, "Pala", "Ernakulam")
    near = [h for h in hits if h["nearby"]]
    assert near and all(h["to_stop"] == "Vyttila" for h in near)
    assert all(not h["nearby"] for h in hits if h["to_stop"] == "Ernakulam")


def test_search_never_returns_same_trip_twice(client):
    stops = [s["name"] for s in client.get("/stops", params={"searchable": True}).json()]
    pivots = [s for s in stops if s in ("Pala", "Ramapuram", "Valavoor", "Nechiphuzhoor", "Koothattukulam",
                                         "Ernakulam", "Vyttila", "Uzhavoor", "Thrissur", "Piravom")]
    for a, b in itertools.permutations(pivots, 2):
        ids = [h["trip_id"] for h in search(client, a, b)]
        assert len(ids) == len(set(ids)), (a, b)


def test_direction_comes_from_stop_order_only(client):
    fwd = {h["trip_id"] for h in search(client, "Pala", "Koothattukulam")}
    back = {h["trip_id"] for h in search(client, "Koothattukulam", "Pala")}
    assert fwd.isdisjoint(back)


def test_response_fields_and_times_make_sense(client):
    h = search(client, "Pala", "Ramapuram")[0]
    for k in ("trip_id", "operator", "bus_class", "departs", "arrives", "duration_min", "towards", "nearby",
              "runs_weekends", "fare"):
        assert k in h
    assert h["duration_min"] > 0


def test_duration_never_negative_even_past_midnight(client):
    for d in client.get("/trips/destinations", params={"from_stop": "Pala"}).json():
        for h in search(client, "Pala", d["name"]):
            assert 0 <= h["duration_min"] < 1440, h


def test_after_filter(client):
    assert all(h["departs"] >= "12:00" for h in search(client, "Pala", "Ramapuram", after="12:00"))


def test_unknown_stop_is_404_never_remapped(client):
    assert client.get("/trips/search", params={"from_stop": "Nowhereville", "to_stop": "Pala"}).status_code == 404


def test_same_stop_is_400(client):
    assert client.get("/trips/search", params={"from_stop": "Pala", "to_stop": "Pala"}).status_code == 400


def test_trip_detail_matches_card_by_id(client):
    h = search(client, "Pala", "Ramapuram")[0]
    d = client.get(f"/trips/{h['trip_id']}").json()
    names = [s["stop"] for s in d["stops"]]
    assert names.index("Pala") < names.index("Ramapuram")
    times = {s["stop"]: s["time"] for s in d["stops"]}
    assert times["Pala"] == h["departs"] and times["Ramapuram"] == h["arrives"]
    assert [s["seq"] for s in d["stops"]] == sorted(s["seq"] for s in d["stops"])
    assert client.get("/trips/nope").status_code == 404


def test_destinations_only_reachable_after_from(client):
    dests = {d["name"] for d in client.get("/trips/destinations", params={"from_stop": "Pala"}).json()}
    assert "Ramapuram" in dests and "Pala" not in dests
    for d in dests:
        assert search(client, "Pala", d), d


def test_fares_from_data_not_code(client):
    fares = {(f["from_stop"], f["to_stop"], f["bus_class"]): f["amount"] for f in client.get("/fares").json()}
    assert fares[("IIIT Kottayam Gate", "Pala", "ANY")] == 18 and fares[("Pala", "IIIT Kottayam Gate", "ANY")] == 18
    assert fares[("Pala", "Ernakulam", "LS")] == 74
    assert fares[("Pala", "Ernakulam", "SF")] == 81 and fares[("Pala", "Ernakulam", "FP")] == 81


def test_routes_endpoint_exposes_owner_gaps(client):
    r2 = next(r for r in client.get("/routes").json() if r["code"] == "R2")
    assert [(s["stop"], s["offset_min_from_prev"]) for s in r2["stops"]] == [
        ("Pala", None), ("Valavoor", 15), ("Uzhavoor", 10), ("Koothattukulam", 30)]
