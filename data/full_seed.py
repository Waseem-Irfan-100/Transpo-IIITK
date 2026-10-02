"""
full_seed.py
============
1. Migrate DB schema: add lat/lon to bus_stops, add columns to routes
2. Seed bus_stops with lat/lng from researched coordinates
3. Seed routes (4 routes with name, number, description, stops list)
4. Re-seed bus_departures from Excel (Trips_Full + New_Trips)
5. Update Excel Routes sheet with the 4 routes
"""

import sqlite3
import pandas as pd
import numpy as np
import json
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

DB_PATH = "backend/transpo.db"
EXCEL_PATH = "data/db_export/transpo_database.xlsx"

# ─────────────────────────────────────────────────────────────────────────────
# 1. STOPS WITH COORDINATES
# ─────────────────────────────────────────────────────────────────────────────

STOPS_DATA = [
    # Core IIIT-K route stops
    {"id": "koothattukulam",     "name": "Koothattukulam",      "short_name": "Koothattukulam", "lat": 9.8648, "lon": 76.5956},
    {"id": "ramapuram",          "name": "Ramapuram",           "short_name": "Ramapuram",      "lat": 9.7964, "lon": 76.6600},
    {"id": "nechiphuzhoor",      "name": "Nechiphuzhoor",       "short_name": "Nechi",          "lat": 9.7600, "lon": 76.6740},  # near Pala-Koothattukulam road
    {"id": "pala",               "name": "Pala",                "short_name": "Pala",           "lat": 9.7130, "lon": 76.6830},
    {"id": "paika",              "name": "Paika",               "short_name": "Paika",          "lat": 9.6720, "lon": 76.7180},
    {"id": "ponkunnam",          "name": "Ponkunnam",           "short_name": "Ponkunnam",      "lat": 9.6223, "lon": 76.7878},
    {"id": "kanjirappally",      "name": "Kanjirappally",       "short_name": "Kanjirappally",  "lat": 9.5580, "lon": 76.7870},
    {"id": "mundakkayam",        "name": "Mundakkayam",         "short_name": "Mundakkayam",    "lat": 9.5140, "lon": 76.8750},
    {"id": "erumely",            "name": "Erumely",             "short_name": "Erumely",        "lat": 9.4710, "lon": 76.7650},
    {"id": "peruvanthanam",      "name": "Peruvanthanam",       "short_name": "Peruvanthanam",  "lat": 9.5270, "lon": 77.0140},
    {"id": "kuttikkanam",        "name": "Kuttikkanam",         "short_name": "Kuttikkanam",    "lat": 9.6100, "lon": 77.0120},
    {"id": "peermedu",           "name": "Peermedu",            "short_name": "Peermedu",       "lat": 9.5960, "lon": 76.9890},
    {"id": "vandiperiyar",       "name": "Vandiperiyar",        "short_name": "Vandiperiyar",   "lat": 9.6160, "lon": 77.0390},
    {"id": "kumily",             "name": "Kumily",              "short_name": "Kumily",         "lat": 9.6041, "lon": 77.1628},
    {"id": "thekkady",           "name": "Thekkady",            "short_name": "Thekkady",       "lat": 9.5998, "lon": 77.1695},
    {"id": "anchalpetty",        "name": "Anchalpetty",         "short_name": "Anchalpetty",    "lat": 9.5490, "lon": 76.9800},
    {"id": "kottayam",           "name": "Kottayam",            "short_name": "Kottayam",       "lat": 9.5916, "lon": 76.5222},
    {"id": "ettumanoor",         "name": "Ettumanoor",          "short_name": "Ettumanoor",     "lat": 9.6643, "lon": 76.5627},
    {"id": "ranny",              "name": "Ranny",               "short_name": "Ranny",          "lat": 9.3853, "lon": 76.7849},
    {"id": "vagamon",            "name": "Vagamon",             "short_name": "Vagamon",        "lat": 9.6878, "lon": 76.9069},
    {"id": "elappara",           "name": "Elappara",            "short_name": "Elappara",       "lat": 9.6700, "lon": 77.0700},
    {"id": "kattapana",          "name": "Kattapana",           "short_name": "Kattapana",      "lat": 9.7562, "lon": 77.1141},
    {"id": "thulapalli",         "name": "Thulapalli",          "short_name": "Thulapalli",     "lat": 9.5500, "lon": 76.8300},
    {"id": "vadasserikkara",     "name": "Vadasserikkara",      "short_name": "Vadasserikkara", "lat": 9.3300, "lon": 76.8750},
    {"id": "maniyar",            "name": "Maniyar",             "short_name": "Maniyar",        "lat": 9.3500, "lon": 76.9400},
    {"id": "chittar",            "name": "Chittar",             "short_name": "Chittar",        "lat": 9.3200, "lon": 76.9600},
    {"id": "seethathode",        "name": "Seethathode",         "short_name": "Seethathode",    "lat": 9.3252, "lon": 76.9697},
    # Route 2 specific
    {"id": "valavoor",           "name": "Valavoor",            "short_name": "Valavoor",       "lat": 9.7453, "lon": 76.6442},
    {"id": "uzhavoor",           "name": "Uzhavoor",            "short_name": "Uzhavoor",       "lat": 9.7873, "lon": 76.6100},
    {"id": "monippally",         "name": "Monippally",          "short_name": "Monippally",     "lat": 9.8084, "lon": 76.5755},
    {"id": "elanji",             "name": "Elanji",              "short_name": "Elanji",         "lat": 9.8349, "lon": 76.5381},
    {"id": "piravom",            "name": "Piravom",             "short_name": "Piravom",        "lat": 9.8730, "lon": 76.4920},
    {"id": "thrippunithura",     "name": "Thrippunithura",      "short_name": "Tripunithura",   "lat": 9.9440, "lon": 76.3490},
    {"id": "vyttila_hub",        "name": "Vyttila Hub",         "short_name": "Vyttila",        "lat": 9.9690, "lon": 76.3210},
    {"id": "ernakulam",          "name": "Ernakulam",           "short_name": "Ernakulam",      "lat": 9.9816, "lon": 76.2999},
    {"id": "bharananganam",      "name": "Bharananganam",       "short_name": "Bharananganam",  "lat": 9.6930, "lon": 76.7450},
    {"id": "erattupetta",        "name": "Erattupetta",         "short_name": "Erattupetta",    "lat": 9.6877, "lon": 76.7793},
    {"id": "iiit_kottayam_gate", "name": "IIIT Kottayam Gate", "short_name": "IIIT-K Gate",   "lat": 9.7780, "lon": 76.6490},
    {"id": "muvattupuzha",       "name": "Muvattupuzha",        "short_name": "Muvattupuzha",   "lat": 9.9885, "lon": 76.5784},
    {"id": "perumbavoor",        "name": "Perumbavoor",         "short_name": "Perumbavoor",    "lat": 10.1080, "lon": 76.4780},
    {"id": "aluva",              "name": "Aluva",               "short_name": "Aluva",          "lat": 10.1073, "lon": 76.3572},
    {"id": "angamaly",           "name": "Angamaly",            "short_name": "Angamaly",       "lat": 10.1962, "lon": 76.3877},
    {"id": "chalakudy",          "name": "Chalakudy",           "short_name": "Chalakudy",      "lat": 10.3001, "lon": 76.3335},
    {"id": "puthukkad",          "name": "Puthukkad",           "short_name": "Puthukkad",      "lat": 10.2650, "lon": 76.3870},
    {"id": "thrissur",           "name": "Thrissur",            "short_name": "Thrissur",       "lat": 10.5276, "lon": 76.2144},
    {"id": "kunnamkulam",        "name": "Kunnamkulam",         "short_name": "Kunnamkulam",    "lat": 10.6432, "lon": 76.0774},
    {"id": "guruvayoor",         "name": "Guruvayoor",          "short_name": "Guruvayoor",     "lat": 10.5943, "lon": 76.0409},
    {"id": "kozhikode",          "name": "Kozhikode",           "short_name": "Kozhikode",      "lat": 11.2588, "lon": 75.7804},
    {"id": "kozhikode_university","name": "Kozhikode University","short_name": "KU",            "lat": 11.1750, "lon": 75.8500},
    {"id": "koyilandy",          "name": "Koyilandy",           "short_name": "Koyilandy",      "lat": 11.4414, "lon": 75.7189},
    {"id": "vadakara",           "name": "Vadakara",            "short_name": "Vadakara",       "lat": 11.6048, "lon": 75.5897},
    {"id": "thalassery",         "name": "Thalassery",          "short_name": "Thalassery",     "lat": 11.7489, "lon": 75.4918},
    {"id": "kuthuparamba",       "name": "Kuthuparamba",        "short_name": "Kuthuparamba",   "lat": 11.8155, "lon": 75.5738},
    {"id": "mattannur",          "name": "Mattannur",           "short_name": "Mattannur",      "lat": 11.9288, "lon": 75.5707},
    {"id": "iritty",             "name": "Iritty",              "short_name": "Iritty",         "lat": 11.9830, "lon": 75.6380},
    {"id": "payyavoor",          "name": "Payyavoor",           "short_name": "Payyavoor",      "lat": 12.0050, "lon": 75.5840},
    {"id": "chandanakampara",    "name": "Chandanakampara",     "short_name": "Chandanakampara","lat": 11.9100, "lon": 75.6480},
    {"id": "nadakkavu",          "name": "Nadakkavu",           "short_name": "Nadakkavu",      "lat": 11.2700, "lon": 75.8100},
    {"id": "arakkunnam",         "name": "Arakkunnam",          "short_name": "Arakkunnam",     "lat": 10.0590, "lon": 76.5900},
    {"id": "changaramkulam",     "name": "Changaramkulam",      "short_name": "Changaramkulam", "lat": 10.4640, "lon": 76.2120},
    {"id": "edappal",            "name": "Edappal",             "short_name": "Edappal",        "lat": 10.7760, "lon": 76.0180},
    {"id": "kuttipuram",         "name": "Kuttipuram",          "short_name": "Kuttipuram",     "lat": 10.9000, "lon": 75.9330},
    {"id": "valanchery",         "name": "Valanchery",          "short_name": "Valanchery",     "lat": 10.8680, "lon": 76.0040},
    {"id": "kottakkal",          "name": "Kottakkal",           "short_name": "Kottakkal",      "lat": 11.0020, "lon": 76.0230},
    {"id": "varapuzha",          "name": "Varapuzha",           "short_name": "Varapuzha",      "lat": 10.1250, "lon": 76.2290},
    {"id": "paravoor_north",     "name": "Paravoor North",      "short_name": "Paravoor N",     "lat": 10.2153, "lon": 76.2171},
    {"id": "kodungallur",        "name": "Kodungallur",         "short_name": "Kodungallur",    "lat": 10.2310, "lon": 76.2020},
    {"id": "triprayar",          "name": "Triprayar",           "short_name": "Triprayar",      "lat": 10.4075, "lon": 76.0938},
    {"id": "ponnani",            "name": "Ponnani",             "short_name": "Ponnani",        "lat": 10.7748, "lon": 75.9224},
    {"id": "tirur",              "name": "Tirur",               "short_name": "Tirur",          "lat": 10.9116, "lon": 75.9229},
    {"id": "tanur",              "name": "Tanur",               "short_name": "Tanur",          "lat": 10.9869, "lon": 75.8615},
    {"id": "parappanangadi",     "name": "Parappanangadi",      "short_name": "Parappanangadi", "lat": 11.0575, "lon": 75.8498},
    {"id": "high_court_kochi",   "name": "High Court, Kochi",   "short_name": "High Court",     "lat": 9.9785, "lon": 76.2946},
    {"id": "amrutha_hospital",   "name": "Amrutha Hospital",    "short_name": "Amrutha Hospital","lat": 9.9640, "lon": 76.3100},
    {"id": "vaikom",             "name": "Vaikom",              "short_name": "Vaikom",         "lat": 9.7532, "lon": 76.3929},
    {"id": "palakkad",           "name": "Palakkad",            "short_name": "Palakkad",       "lat": 10.7867, "lon": 76.6548},
    {"id": "kannur",             "name": "Kannur",              "short_name": "Kannur",         "lat": 11.8745, "lon": 75.3704},
    {"id": "pathanamthitta",     "name": "Pathanamthitta",      "short_name": "Pathanamthitta", "lat": 9.2648, "lon": 76.7870},
    {"id": "sultan_bathery",     "name": "Sultan Bathery",      "short_name": "Sultan Bathery", "lat": 11.6633, "lon": 76.2601},
    {"id": "mannarkkad",         "name": "Mannarkkad",          "short_name": "Mannarkkad",     "lat": 10.9922, "lon": 76.4685},
    {"id": "anaikatti",          "name": "Anaikatti",           "short_name": "Anaikatti",      "lat": 11.0200, "lon": 76.7210},
    {"id": "thamarassery",       "name": "Thamarassery",        "short_name": "Thamarassery",   "lat": 11.4218, "lon": 75.9093},
    {"id": "adivaram",           "name": "Adivaram",            "short_name": "Adivaram",       "lat": 11.4900, "lon": 75.9700},
    {"id": "vythiri",            "name": "Vythiri",             "short_name": "Vythiri",        "lat": 11.5470, "lon": 76.0440},
    {"id": "kalpetta",           "name": "Kalpetta",            "short_name": "Kalpetta",       "lat": 11.6088, "lon": 76.0824},
    {"id": "uthimoodu",          "name": "Uthimoodu",           "short_name": "Uthimoodu",      "lat": 9.4100, "lon": 76.7200},
    {"id": "perikkalloor",       "name": "Perikkalloor",        "short_name": "Perikkalloor",   "lat": 11.6200, "lon": 76.1900},
]

# ─────────────────────────────────────────────────────────────────────────────
# 2. ROUTES DATA
# ─────────────────────────────────────────────────────────────────────────────

ROUTES_DATA = [
    {
        "route_id": "route_1",
        "route_number": "R1",
        "name": "Koothattukulam - Pala - Kumily",
        "description": "Main NH-183 corridor serving IIIT-K campus. Connects Koothattukulam, Ramapuram, Nechiphuzhoor, Pala and extends to Kottayam, Kumily and Thekkady. Core student commuter route.",
        "start_stop": "koothattukulam",
        "end_stop": "kumily",
        "total_trips": 221,
        "directions": json.dumps({
            "koothattukulam_to_pala": ["Koothattukulam", "Ramapuram", "Nechiphuzhoor", "Pala", "Paika", "Ponkunnam", "Kanjirappally", "Mundakkayam", "Kumily", "Thekkady"],
            "pala_to_koothattukulam": ["Pala", "Nechiphuzhoor", "Ramapuram", "Koothattukulam"]
        })
    },
    {
        "route_id": "route_2",
        "route_number": "R2",
        "name": "Pala - Valavoor - Koothattukulam",
        "description": "Connects Pala to Koothattukulam via the Valavoor-Uzhavoor corridor. Many buses continue to Ernakulam (Vyttila, High Court), Thrissur, and Kozhikode.",
        "start_stop": "pala",
        "end_stop": "koothattukulam",
        "total_trips": 135,
        "directions": json.dumps({
            "pala_to_koothattukulam": ["Pala", "Valavoor", "Uzhavoor", "Monippally", "Elanji", "Koothattukulam", "Piravom", "Thrippunithura", "Vyttila Hub", "Ernakulam"],
            "koothattukulam_to_pala": ["Koothattukulam", "Uzhavoor", "Valavoor", "Pala", "Bharananganam", "Erattupetta", "Kattapana"]
        })
    },
    {
        "route_id": "route_3",
        "route_number": "R3",
        "name": "Ernakulam - Pala - Seethathode / Kozhikode",
        "description": "Long-distance route from Ernakulam/Vyttila through the Koothattukulam-Pala corridor to Seethathode, Ranny, or northward to Thrissur and Kozhikode.",
        "start_stop": "ernakulam",
        "end_stop": "seethathode",
        "total_trips": 42,
        "directions": json.dumps({
            "ernakulam_to_seethathode": ["Ernakulam", "Vyttila Hub", "Thrippunithura", "Piravom", "Koothattukulam", "Ramapuram", "Nechiphuzhoor", "Pala", "Ponkunnam", "Kanjirappally", "Erumely", "Ranny", "Vadasserikkara", "Maniyar", "Chittar", "Seethathode"],
            "ernakulam_to_pathanamthitta": ["Ernakulam", "Vyttila Hub", "Thrippunithura", "Piravom", "Koothattukulam", "Ramapuram", "Nechiphuzhoor", "Pala", "Pathanamthitta"],
            "erumely_to_chandanakampara": ["Erumely", "Changaramkulam", "Edappal", "Kuttipuram", "Valanchery", "Kottakkal", "Kozhikode University", "Kozhikode", "Chandanakampara"]
        })
    },
    {
        "route_id": "route_4",
        "route_number": "R4",
        "name": "Ernakulam - Valavoor - Erumely",
        "description": "Ernakulam (Vyttila) to Erumely via Piravom, Uzhavoor, Valavoor, and Pala. Some buses continue further to Kozhikode.",
        "start_stop": "vyttila_hub",
        "end_stop": "erumely",
        "total_trips": 13,
        "directions": json.dumps({
            "ernakulam_to_erumely_via_valavoor": ["Vyttila Hub", "Thrippunithura", "Piravom", "Elanji", "Monippally", "Uzhavoor", "Valavoor", "Pala", "Ponkunnam", "Kanjirappally", "Erumely"]
        })
    },
]

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def stop_name_to_id(name):
    """Normalize a stop name to a DB stop_id."""
    if not name or str(name).strip().lower() in ("nan", "none", ""):
        return None
    n = str(name).strip().lower()
    n = n.replace(" ", "_").replace(",", "").replace(".", "").replace("-", "_").replace("'", "")
    
    # Fix spelling discrepancy for Nechiphuzhoor
    if n == "nechiphuzhoor":
        n = "nechiphuzhoor"
        
    return n


def process_departures(df, conn, cursor):
    """Insert rows from Excel sheet into bus_departures."""
    df = df.replace({np.nan: None})
    df = df.sort_values(by=["Trip ID", "Arrival Time"])

    trip_destinations = {}
    for trip_id, group in df.groupby("Trip ID"):
        trip_destinations[trip_id] = str(group.iloc[-1]["Stop"]).strip()

    inserted = 0
    seen_deps = set()
    
    for _, row in df.iterrows():
        stop_name = str(row["Stop"]).strip()
        stop_id = stop_name_to_id(stop_name)
        if not stop_id:
            continue

        operator = str(row.get("Operator", "")).strip()
        cls = str(row.get("Class", "")).strip()
        if cls.lower() in ("private", "none", "nan", ""):
            bus_type = "private"
            bus_class = None
        else:
            bus_type = "ksrtc"
            bus_class = cls if cls.lower() not in ("nan", "none", "") else None

        destination = trip_destinations.get(row["Trip ID"], "")
        note = row.get("Note")
        if note and str(note).lower() in ("nan", "none"):
            note = None

        arr_time = str(row["Arrival Time"]).strip()
        if not arr_time or arr_time.lower() in ("none", "nan"):
            continue
        if len(arr_time) == 8:
            arr_time = arr_time[:5]
            
        # Deduplicate departures (same stop, time, operator, destination)
        dep_key = (stop_id, arr_time, operator, destination)
        if dep_key in seen_deps:
            continue
        seen_deps.add(dep_key)

        # Ensure stop exists
        cursor.execute("SELECT id FROM bus_stops WHERE id = ?", (stop_id,))
        if not cursor.fetchone():
            cursor.execute(
                "INSERT OR IGNORE INTO bus_stops (id, name, short_name, lat, lon) VALUES (?, ?, ?, NULL, NULL)",
                (stop_id, stop_name, stop_name)
            )

        cursor.execute("""
            INSERT INTO bus_departures (stop_id, time, operator, type, bus_class, destination, note)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (stop_id, arr_time, operator, bus_type, bus_class, destination, note))
        inserted += 1

    conn.commit()
    print(f"  Inserted {inserted} departure records.")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ── STEP 1: Migrate schema ───────────────────────────────────────────────
    print("Step 1: Migrating DB schema...")

    # Add lat/lon to bus_stops if missing
    existing_cols = [r[1] for r in cursor.execute("PRAGMA table_info(bus_stops)").fetchall()]
    if "lat" not in existing_cols:
        cursor.execute("ALTER TABLE bus_stops ADD COLUMN lat REAL")
        print("  Added lat column to bus_stops")
    if "lon" not in existing_cols:
        cursor.execute("ALTER TABLE bus_stops ADD COLUMN lon REAL")
        print("  Added lon column to bus_stops")

    # Add extra columns to routes if missing
    existing_route_cols = [r[1] for r in cursor.execute("PRAGMA table_info(routes)").fetchall()]
    for col, coltype in [("description", "VARCHAR"), ("start_stop", "VARCHAR"), ("end_stop", "VARCHAR"),
                         ("total_trips", "INTEGER"), ("directions", "TEXT"), ("route_id", "VARCHAR")]:
        if col not in existing_route_cols:
            cursor.execute(f"ALTER TABLE routes ADD COLUMN {col} {coltype}")
            print(f"  Added {col} column to routes")

    conn.commit()
    print("  Schema migration done.")

    # ── STEP 2: Seed bus_stops ───────────────────────────────────────────────
    print("\nStep 2: Seeding bus_stops with lat/lng...")
    cursor.execute("DELETE FROM bus_departures")
    cursor.execute("DELETE FROM bus_stops")
    conn.commit()

    for s in STOPS_DATA:
        cursor.execute("""
            INSERT OR REPLACE INTO bus_stops (id, name, short_name, lat, lon)
            VALUES (?, ?, ?, ?, ?)
        """, (s["id"], s["name"], s["short_name"], s["lat"], s["lon"]))
    conn.commit()
    print(f"  Inserted {len(STOPS_DATA)} stops.")

    # ── STEP 3: Seed routes ──────────────────────────────────────────────────
    print("\nStep 3: Seeding routes...")
    cursor.execute("DELETE FROM routes")
    conn.commit()

    for i, r in enumerate(ROUTES_DATA, start=1):
        cursor.execute("""
            INSERT INTO routes (id, name, route_number, description, start_stop, end_stop, total_trips, directions, route_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (i, r["name"], r["route_number"], r["description"],
              r["start_stop"], r["end_stop"], r["total_trips"], r["directions"], r["route_id"]))
    conn.commit()
    print(f"  Inserted {len(ROUTES_DATA)} routes.")

    # ── STEP 4: Seed bus_departures from Excel ───────────────────────────────
    print("\nStep 4: Seeding bus_departures from Excel...")

    print("  Loading Trips_Full (Readable)...")
    df_full = pd.read_excel(EXCEL_PATH, sheet_name="Trips_Full (Readable)")
    process_departures(df_full, conn, cursor)

    print("  Loading New_Trips...")
    df_new = pd.read_excel(EXCEL_PATH, sheet_name="New_Trips")
    process_departures(df_new, conn, cursor)

    # ── STEP 5: Update Excel Routes sheet ───────────────────────────────────
    print("\nStep 5: Updating Excel Routes sheet...")
    routes_df = pd.DataFrame([
        {
            "Route ID": r["route_id"],
            "Route Number": r["route_number"],
            "Name": r["name"],
            "Description": r["description"],
            "Start Stop": r["start_stop"],
            "End Stop": r["end_stop"],
            "Total Trips": r["total_trips"],
        }
        for r in ROUTES_DATA
    ])

    stops_df = pd.DataFrame([
        {"Stop ID": s["id"], "Name": s["name"], "Short Name": s["short_name"],
         "Latitude": s["lat"], "Longitude": s["lon"]}
        for s in STOPS_DATA
    ])

    with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        routes_df.to_excel(writer, sheet_name="Routes", index=False)
        stops_df.to_excel(writer, sheet_name="Stops", index=False)

    print("  Updated 'Routes' and 'Stops' sheets in Excel.")

    # ── Summary ──────────────────────────────────────────────────────────────
    total_stops = cursor.execute("SELECT COUNT(*) FROM bus_stops").fetchone()[0]
    total_routes = cursor.execute("SELECT COUNT(*) FROM routes").fetchone()[0]
    total_deps = cursor.execute("SELECT COUNT(*) FROM bus_departures").fetchone()[0]

    conn.close()
    print(f"\n=== Done ===")
    print(f"  Stops:      {total_stops}")
    print(f"  Routes:     {total_routes}")
    print(f"  Departures: {total_deps}")


if __name__ == "__main__":
    main()
