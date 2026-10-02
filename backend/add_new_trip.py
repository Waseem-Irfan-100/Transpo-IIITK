import sqlite3
import pandas as pd
import json
import uuid

db_path = 'd:/Projects/transpo/backend/transpo2.db'
excel_path = 'd:/Projects/transpo/backend/trips_full_updated.xlsx'
json_path = 'd:/Projects/transpo/backend/app/trips_full.json'

conn = sqlite3.connect(db_path)
c = conn.cursor()

# Insert into transpo2.db
departures = [
    ('vyttila', '18:15', 'KSRTC', 'ksrtc', 'FP', 'Erattupetta', 'via Piravom, Uzhavoor, Pala'),
    ('piravom', '19:15', 'KSRTC', 'ksrtc', 'FP', 'Erattupetta', 'via Uzhavoor, Pala'),
    ('elanji', '19:35', 'KSRTC', 'ksrtc', 'FP', 'Erattupetta', 'via Uzhavoor, Pala'),
    ('uzhavoor', '19:55', 'KSRTC', 'ksrtc', 'FP', 'Erattupetta', 'via Pala'),
    ('pala', '20:20', 'KSRTC', 'ksrtc', 'FP', 'Erattupetta', 'via Bharananganam'),
    ('bharananganam', '20:35', 'KSRTC', 'ksrtc', 'FP', 'Erattupetta', ''),
    ('erattupetta', '20:50', 'KSRTC', 'ksrtc', 'FP', 'Erattupetta', '')
]

for dep in departures:
    # Ensure stop exists
    c.execute("INSERT OR IGNORE INTO bus_stops (id, name, short_name) VALUES (?, ?, ?)", 
              (dep[0], dep[0].capitalize(), dep[0].capitalize()))
    
    # Insert departure
    c.execute("""
        INSERT INTO bus_departures (stop_id, time, operator, type, bus_class, destination, note)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, dep)

conn.commit()
conn.close()

# Append to JSON
new_trip_id = f"trip_{uuid.uuid4().hex[:6]}"
stops_data = [
    {"trip_id": new_trip_id, "route": "custom_route", "operator": "KSRTC", "class": "FP", "direction": "vyttila_to_erattupetta", "stop": "Vyttila", "arrival_time": "18:15", "confidence": "estimated", "note": "Erattupetta"},
    {"trip_id": new_trip_id, "route": "custom_route", "operator": "KSRTC", "class": "FP", "direction": "vyttila_to_erattupetta", "stop": "Piravom", "arrival_time": "19:15", "confidence": "estimated", "note": "Erattupetta"},
    {"trip_id": new_trip_id, "route": "custom_route", "operator": "KSRTC", "class": "FP", "direction": "vyttila_to_erattupetta", "stop": "Elanji", "arrival_time": "19:35", "confidence": "estimated", "note": "Erattupetta"},
    {"trip_id": new_trip_id, "route": "custom_route", "operator": "KSRTC", "class": "FP", "direction": "vyttila_to_erattupetta", "stop": "Uzhavoor", "arrival_time": "19:55", "confidence": "estimated", "note": "Erattupetta"},
    {"trip_id": new_trip_id, "route": "custom_route", "operator": "KSRTC", "class": "FP", "direction": "vyttila_to_erattupetta", "stop": "Pala", "arrival_time": "20:20", "confidence": "observed", "note": "Erattupetta"},
    {"trip_id": new_trip_id, "route": "custom_route", "operator": "KSRTC", "class": "FP", "direction": "vyttila_to_erattupetta", "stop": "Bharananganam", "arrival_time": "20:35", "confidence": "estimated", "note": "Erattupetta"},
    {"trip_id": new_trip_id, "route": "custom_route", "operator": "KSRTC", "class": "FP", "direction": "vyttila_to_erattupetta", "stop": "Erattupetta", "arrival_time": "20:50", "confidence": "estimated", "note": "Erattupetta"}
]

try:
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    data.extend(stops_data)
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)
except Exception as e:
    print("Error appending to JSON:", e)

# Append to Excel
try:
    df = pd.read_excel(excel_path)
    new_df = pd.DataFrame(stops_data)
    combined_df = pd.concat([df, new_df], ignore_index=True)
    combined_df.to_excel(excel_path, index=False)
except Exception as e:
    print("Error appending to Excel:", e)

print("Trip added successfully to DB, JSON, and Excel")
