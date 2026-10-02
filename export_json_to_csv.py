"""
export_json_to_csv.py
Exports all sections of gtfs_buses.json to readable CSV files.
"""
import json, csv, os

JSON_PATH = os.path.join(os.path.dirname(__file__), "data", "gtfs_buses.json")
OUT_DIR   = os.path.join(os.path.dirname(__file__), "data", "db_export")
os.makedirs(OUT_DIR, exist_ok=True)

with open(JSON_PATH, "r", encoding="utf-8-sig") as f:
    data = json.load(f)

def write_csv(name, rows, fields):
    out = os.path.join(OUT_DIR, f"{name}.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"  {name}.csv  -> {len(rows)} rows")

# ── stops ─────────────────────────────────────────────────────────────────────
stops = data.get("stops", [])
write_csv("stops", stops, ["id", "name", "lat", "lon"])

# ── routes ───────────────────────────────────────────────────────────────────
routes = data.get("routes", [])
route_rows = []
for r in routes:
    dirs = r.get("directions", {})
    route_rows.append({
        "id":            r["id"],
        "name":          r["name"],
        "bidirectional": r.get("bidirectional", True),
        "directions":    " | ".join(dirs.keys()),
        "stops_forward": " -> ".join(list(dirs.values())[0]) if dirs else "",
    })
write_csv("routes", route_rows, ["id", "name", "bidirectional", "directions", "stops_forward"])

# ── trips ────────────────────────────────────────────────────────────────────
trips = data.get("trips", [])
trip_rows = []
for t in trips:
    trip_rows.append({
        "id":           t["id"],
        "route_id":     t.get("route_id", ""),
        "operator":     t.get("operator", ""),
        "bus_class":    t.get("bus_class", ""),
        "direction":    t.get("direction", ""),
        "origin":       t.get("origin", ""),
        "destination":  t.get("destination", ""),
        "note":         t.get("note", ""),
        "observed_stop":t.get("observed_stop", ""),
        "data_source":  t.get("data_source", ""),
    })
write_csv("trips", trip_rows,
    ["id","route_id","operator","bus_class","direction","origin","destination","note","observed_stop","data_source"])

# ── stop_times ───────────────────────────────────────────────────────────────
stop_times = data.get("stop_times", [])
write_csv("stop_times", stop_times,
    ["trip_id","stop_id","stop_sequence","departure_time","time_confidence"])

# ── summary report ───────────────────────────────────────────────────────────
print(f"\nSummary")
print(f"  Stops:       {len(stops)}")
print(f"  Routes:      {len(routes)}")
print(f"  Trips:       {len(trips)}")
print(f"  Stop-times:  {len(stop_times)}")

# operator breakdown
from collections import Counter
ops = Counter(t.get("operator","?") for t in trips)
print(f"\nTrips by Operator:")
for op, cnt in ops.most_common():
    print(f"  {op:<20} {cnt}")

# route breakdown
rts = Counter(t.get("route_id","?") for t in trips)
print(f"\nTrips by Route:")
for rt, cnt in rts.most_common():
    print(f"  {rt:<12} {cnt}")

print(f"\nAll CSVs written to: {OUT_DIR}")
