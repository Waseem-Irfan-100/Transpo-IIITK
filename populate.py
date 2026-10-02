import json, re, os
from models import Stop, Route, RouteStop, Operator, Trip, StopTime, SegmentTime, get_engine, init_db

DB_PATH = "/mnt/user-data/outputs/transpo_bus.db"
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

engine = get_engine(DB_PATH)
Session = init_db(engine)
session = Session()

# ---------------------------------------------------------------------------
# 1. STOPS - parsed from metadata.txt coordinate list
# ---------------------------------------------------------------------------
COORD_RE = re.compile(r"^([A-Za-z0-9()/ .'-]+):\s*~?(-?\d+\.\d+),\s*~?(-?\d+\.\d+)\s*$")
stops_by_name = {}

with open("/home/claude/metadata.txt", encoding="utf-8") as f:
    lines = f.readlines()

for line in lines:
    line = line.strip()
    if not line or line.startswith("Routes"):
        break
    m = COORD_RE.match(line)
    if m:
        name, lat, lon = m.group(1).strip(), float(m.group(2)), float(m.group(3))
        stops_by_name[name] = Stop(name=name, lat=lat, lon=lon)
    elif ":" in line:
        # placeholder / no-coordinate entries e.g. "DC Road: [not a single geographic point]"
        name = line.split(":", 1)[0].strip()
        stops_by_name[name] = Stop(name=name, lat=None, lon=None,
                                    note="No reliable coordinates in source data")

# extra sub-locations from the new travel-time data (distinct points within Pala,
# plus a campus reference point) - not in the original coordinate list
for extra_name, note in [
    ("Pala KSRTC Stand", "Main KSRTC bus stand in Pala town"),
    ("Pala Kottaramattam", "Private-bus junction in Pala town, en route to the KSRTC stand"),
    ("IIIT Kottayam Gate", "Campus gate reference point (independent source, not from route trip data)"),
]:
    stops_by_name[extra_name] = Stop(name=extra_name, lat=None, lon=None, note=note)

for s in stops_by_name.values():
    session.add(s)
session.commit()

# ---------------------------------------------------------------------------
# 2. ROUTES + ROUTE_STOPS - from metadata.txt route descriptions
# ---------------------------------------------------------------------------
ROUTE_DEFS = {
    "route_1": ("Koothattukulam <-> Pala via Ramapuram, Nechiphuzhoor",
                ["Koothattukulam", "Ramapuram", "Nechiphuzhoor", "Pala"]),
    "route_2": ("Koothattukulam <-> Pala via Uzhavoor, Valavoor",
                ["Uzhavoor", "Valavoor", "Pala"]),
    "route_3": ("Ernakulam <-> Erumeli via Piravom, Koothattukulam, Ramapuram, Nechiphuzhoor, "
                "Pala, Bharananganam, Erattupetta, Kanjirapally",
                ["Ernakulam", "Piravom", "Koothattukulam", "Ramapuram", "Nechiphuzhoor", "Pala",
                 "Bharananganam", "Erattupetta", "Kanjirappally", "Erumeli"]),
    "route_4": ("Ernakulam <-> Pala via Piravom, Elanji, Monippally, Uzhavoor, Valavoor",
                ["Ernakulam", "Piravom", "Elanji", "Monippally", "Uzhavoor", "Valavoor", "Pala"]),
    "route_5": ("Pala <-> Vagamon via Bharananganam, Erattupetta",
                ["Pala", "Bharananganam", "Erattupetta", "Vagamon"]),
    "route_6": ("Pala <-> Ranni via Bharananganam, Erattupetta, Kanjirapally, Erumeli",
                ["Pala", "Bharananganam", "Erattupetta", "Kanjirappally", "Erumeli", "Ranni"]),
    "route_7": ("Pala <-> Munnar via Thodupuzha, Adimali, Kallar",
                ["Pala", "Thodupuzha", "Adimali", "Kallar (Munnar area)", "Munnar"]),
    "route_8": ("Pala <-> Kottayam via Ettumanoor",
                ["Pala", "Ettumanoor", "Kottayam"]),
    "route_9": ("Pala -> DC Road via Erattupetta, Vagamon (KSRTC)",
                ["Pala", "Erattupetta", "Vagamon", "DC Road"]),
    "route_10": ("Pala <-> Kozhikode via Nechiphuzhoor, Ramapuram, Koothattukulam, Muvattupuzha, "
                 "Perumbavoor, Angamaly, Chalakudy, Thrissur, Kunnamkulam, Chavakkad, Kuttippuram, Kottakkal",
                 ["Pala", "Nechiphuzhoor", "Ramapuram", "Koothattukulam", "Muvattupuzha", "Perumbavoor",
                  "Angamaly", "Chalakudy", "Thrissur", "Kunnamkulam", "Chavakkad", "Kuttippuram",
                  "Kottakkal", "Kozhikode"]),
    "route_11": ("Pala <-> Vyttila via Valavoor, Uzhavoor, Monippally, Elanji, Piravom",
                 ["Pala", "Valavoor", "Uzhavoor", "Monippally", "Elanji", "Piravom", "Vyttila"]),
    "route_12": ("Pala <-> High Court, Kochi via Valavoor, Uzhavoor, Monippally, Elanji, Piravom, Vyttila",
                 ["Pala", "Valavoor", "Uzhavoor", "Monippally", "Elanji", "Piravom", "Vyttila",
                  "High Court (Kochi)"]),
}

for route_id, (desc, stop_names) in ROUTE_DEFS.items():
    r = Route(route_id=route_id, name=route_id.replace("_", " ").title(), description=desc)
    session.add(r)
    session.flush()
    for i, sname in enumerate(stop_names, start=1):
        stop = stops_by_name.get(sname)
        if stop is None:
            # shouldn't happen, but guard anyway
            stop = Stop(name=sname)
            session.add(stop)
            session.flush()
            stops_by_name[sname] = stop
        session.add(RouteStop(route_id=route_id, stop_id=stop.stop_id, sequence=i))
session.commit()

# ---------------------------------------------------------------------------
# 3. OPERATORS + TRIPS + STOP_TIMES - from trips_cleaned.json
# ---------------------------------------------------------------------------
with open("/mnt/user-data/outputs/trips_cleaned.json", encoding="utf-8") as f:
    cleaned = json.load(f)

operators_by_name = {}
def get_operator(name):
    if name not in operators_by_name:
        op = Operator(name=name)
        session.add(op)
        session.flush()
        operators_by_name[name] = op
    return operators_by_name[name]

n_trips, n_stop_times = 0, 0
for t in cleaned["trips"]:
    op = get_operator(t["operator"])
    confidence = "inferred_full" if t["inferred_full_trip"] else (
        "partial_unresolved" if t["route_id"] in ("route_3", "route_4") else "observed_full"
    )
    trip = Trip(
        trip_id=t["trip_id"],
        route_id=t["route_id"],
        operator_id=op.operator_id,
        direction=t["observed_leg"],
        data_confidence=confidence,
        continues_beyond_last_stop=t["continues_beyond_last_stop"],
        raw_note=t["raw_note"],
    )
    session.add(trip)
    n_trips += 1

    known_stop_name, known_time = list(t["known_times"].items())[0]
    for i, stop_name in enumerate(t["full_stop_sequence"], start=1):
        stop = stops_by_name.get(stop_name)
        if stop is None:
            stop = Stop(name=stop_name)
            session.add(stop)
            session.flush()
            stops_by_name[stop_name] = stop
        is_known = (stop_name == known_stop_name)
        session.add(StopTime(
            trip_id=t["trip_id"],
            stop_id=stop.stop_id,
            sequence=i,
            departure_time=known_time if is_known else None,
            time_confidence="observed" if is_known else "unknown",
        ))
        n_stop_times += 1
session.commit()

# ---------------------------------------------------------------------------
# 4. SEGMENT_TIMES - the leg-duration reference matrix supplied directly
# ---------------------------------------------------------------------------
segments = [
    # (from, to, operator_class, minutes, note)
    ("Nechiphuzhoor", "Pala KSRTC Stand", "KSRTC", 10, "operator-split chain figure"),
    ("Nechiphuzhoor", "Pala KSRTC Stand", "private", 15, "operator-split chain figure"),
    ("Nechiphuzhoor", "Pala KSRTC Stand", None, 15, "'Mins to Pala KSRTC' reference table"),
    ("Nechiphuzhoor", "Pala Kottaramattam", None, 5, "'Mins to Pala Kottaramattam' reference table"),
    ("Valavoor", "Pala KSRTC Stand", None, 15, "'Mins to Pala KSRTC' reference table"),
    ("Valavoor", "Pala Kottaramattam", None, 8, "'Mins to Pala Kottaramattam' reference table"),
    ("Ramapuram", "Nechiphuzhoor", "KSRTC", 10, "operator-split chain figure"),
    ("Ramapuram", "Nechiphuzhoor", "private", 15, "operator-split chain figure"),
    ("Ramapuram", "Koothattukulam", None, 30, "chain figure"),
    ("Koothattukulam", "Piravom", None, 45, "chain figure"),
    ("Piravom", "Vyttila", None, 30, "chain figure"),
    ("Vyttila", "Ernakulam", None, 10, "chain figure; Ernakulam Bus stand leg only applies to Ernakulam-bound trips"),
    ("IIIT Kottayam Gate", "Pala", None, 18, "independent source, not tied to a specific bus route"),
    ("Pala", "Vagamon", None, 90, "chain figure; matches route_5"),
]
for frm, to, opclass, mins, note in segments:
    session.add(SegmentTime(from_label=frm, to_label=to, operator_class=opclass,
                             duration_minutes=mins, source_note=note))
session.commit()

print(f"stops: {session.query(Stop).count()}")
print(f"routes: {session.query(Route).count()}")
print(f"route_stops: {session.query(RouteStop).count()}")
print(f"operators: {session.query(Operator).count()}")
print(f"trips: {session.query(Trip).count()}")
print(f"stop_times: {session.query(StopTime).count()}")
print(f"segment_times: {session.query(SegmentTime).count()}")
print(f"\nDB written to {DB_PATH}")
