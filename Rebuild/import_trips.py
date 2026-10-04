"""
Load transpo_database.xlsx  ->  trips / trip_stops tables.   Safe to re-run (wipes and reloads these 2 tables only).

    cd backend
    python -m app.import_trips path/to/transpo_database.xlsx
"""
import re, sys
import pandas as pd
from .database import Base, engine, SessionLocal
from .trips import Trip, TripStop, stop_key

DELETE_TRIPS = {"trip_002"}                       # you asked for this one to be removed
# Trips you described in chat that are not in the Excel. (name, operator, class, [(stop, "HH:MM")])
EXTRA_TRIPS = [
    ("extra_pala_iiitk_0840", "KSRTC", "LS",
     [("Pala", "08:40"), ("Valavoor", "09:00"), ("IIIT Kottayam Gate", "09:05"), ("Ramapuram", "09:20")]),
]

def norm_op(s): return re.sub(r"[^a-z0-9]", "", str(s).lower())
def norm_cls(c):
    c = str(c).strip()
    return "Private" if c.lower() == "private" else c.upper()

def main(path):
    x = pd.ExcelFile(path)
    a = x.parse("Trips_Full (Readable)"); b = x.parse("New_Trips")
    df = pd.concat([a, b], ignore_index=True).rename(columns={"Arrival Time": "tm"})
    bad = df[df.tm.isna()]
    if len(bad): print("skipped rows with no time:", sorted(bad["Trip ID"].unique()))
    df = df.dropna(subset=["tm"])
    df = df[~df["Trip ID"].isin(DELETE_TRIPS)]
    df["tm"] = df.tm.astype(str).str.strip()
    coords = {stop_key(r.Name): (r.Latitude, r.Longitude) for r in x.parse("Stops").itertuples()}

    trips, seen = [], set()
    for tid, g in df.groupby("Trip ID", sort=False):
        g = g.sort_values("tm", kind="stable")                       # chronological = running order
        sig = (norm_op(g.Operator.iloc[0]), tuple(zip(g.Stop.map(stop_key), g.tm)))
        if sig in seen: continue                                      # exact duplicate trip
        seen.add(sig)
        stops = list(zip(g.Stop, g.tm, g.get("Confidence", pd.Series([None]*len(g)))))
        # A bus never visits the same stop twice going one way. When a stop repeats, the rows from
        # the repeat onwards are an extension that got appended twice -> cut them off and report it.
        seen_k, cut = set(), None
        for n, (name, _, _) in enumerate(stops):
            k = stop_key(name)
            if k in seen_k: cut = n; break
            seen_k.add(k)
        if cut is not None:
            print(f"  {tid}: dropped {len(stops)-cut} repeated stop rows from {stops[cut][0]} {stops[cut][1]}")
            stops = stops[:cut]
        trips.append((tid, g.Operator.iloc[0], norm_cls(g.Class.iloc[0]), stops))
    for tid, op, cls, stops in EXTRA_TRIPS:
        trips.append((tid, op, cls, [(s, t, "observed") for s, t in stops]))

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        db.query(TripStop).delete(); db.query(Trip).delete()
        for tid, op, cls, stops in trips:
            t = Trip(trip_id=tid, operator=op, bus_class=cls, origin=stops[0][0], terminus=stops[-1][0])
            for i, (name, tm, conf) in enumerate(stops, 1):
                k = stop_key(name); lat, lon = coords.get(k, (None, None))
                t.stops.append(TripStop(seq=i, stop_key=k, stop_name=name, time=tm,
                                        confidence=None if pd.isna(conf) else conf, lat=lat, lon=lon))
            db.add(t)
        db.commit()
        print(f"loaded {len(trips)} trips,", db.query(TripStop).count(), "stop rows")
    finally:
        db.close()

if __name__ == "__main__":
    main(sys.argv[1])
