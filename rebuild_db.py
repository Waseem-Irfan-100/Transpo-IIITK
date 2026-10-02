import pandas as pd
import sqlite3
import numpy as np
import json
import os
import shutil

DB_PATH = 'backend/transpo.db'
EXCEL_PATH = 'data/db_export/transpo_database.xlsx'
JSON_PATH = 'backend/app/trips_full.json'

def time_to_mins(t_str):
    if not isinstance(t_str, str):
        return -1
    t_str = t_str.strip()
    if len(t_str) == 8:
        t_str = t_str[:5]
    try:
        h, m = map(int, t_str.split(':'))
        return h * 60 + m
    except:
        return -1

def get_db():
    # Force recreate the db to avoid malformed errors
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    # We will use SQLAlchemy to recreate tables if needed, 
    # but the simplest is just to create tables manually here if they don't exist.
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''CREATE TABLE IF NOT EXISTS bus_stops (
        id VARCHAR PRIMARY KEY, name VARCHAR, short_name VARCHAR, lat FLOAT, lon FLOAT)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS bus_departures (
        id INTEGER PRIMARY KEY AUTOINCREMENT, stop_id VARCHAR, time VARCHAR, operator VARCHAR,
        type VARCHAR, bus_class VARCHAR, destination VARCHAR, note VARCHAR,
        FOREIGN KEY(stop_id) REFERENCES bus_stops(id))''')
    conn.commit()
    return conn

def process_sheets(df_full, df_new, conn):
    df = pd.concat([df_full, df_new], ignore_index=True)
    df = df.replace({np.nan: None})
    
    # Exclude trip_002
    df = df[df['Trip ID'] != 'trip_002']
    
    # Process for JSON (trips_full)
    trips_json = []
    
    # Insert into SQLite
    cursor = conn.cursor()
    cursor.execute("DELETE FROM bus_departures")
    cursor.execute("DELETE FROM bus_stops")
    
    # Add our known stops (Nechiphuzhoor, Pala, Ramapuram, etc)
    stops_cache = set()
    
    for trip_id, group in df.groupby('Trip ID'):
        # Fix sorting logic by assuming chronological order in the sheet
        # Or sort by time, handling midnight wrap
        stops_in_trip = []
        for idx, row in group.iterrows():
            arr_time = str(row['Arrival Time']).strip()
            if not arr_time or arr_time.lower() == 'none' or 'nan' in arr_time.lower():
                continue
            if len(arr_time) == 8:
                arr_time = arr_time[:5]
            
            mins = time_to_mins(arr_time)
            stops_in_trip.append({
                'row': row,
                'time': arr_time,
                'mins': mins
            })
            
        # Fix cross-midnight sorting
        if stops_in_trip:
            # Assume first stop is start, if any subsequent stop is < first stop by a lot, add 1440
            start_mins = stops_in_trip[0]['mins']
            for s in stops_in_trip:
                if s['mins'] != -1 and s['mins'] < start_mins - 300: # shifted past midnight
                    s['mins'] += 1440
            
            stops_in_trip.sort(key=lambda x: x['mins'])
            
            # Determine destination
            last_stop = stops_in_trip[-1]['row']['Stop']
            
            for stop_data in stops_in_trip:
                row = stop_data['row']
                stop_name = str(row['Stop']).strip()
                stop_id = stop_name.lower().replace(' ', '_').replace('.', '')
                
                if stop_id not in stops_cache:
                    cursor.execute("INSERT OR IGNORE INTO bus_stops (id, name, short_name) VALUES (?, ?, ?)",
                                   (stop_id, stop_name, stop_name))
                    stops_cache.add(stop_id)
                
                operator = str(row.get('Operator', '')).strip()
                cls = str(row.get('Class', '')).strip()
                
                if cls.lower() == 'private':
                    bus_type = 'private'
                    bus_class = None
                else:
                    bus_type = 'ksrtc'
                    bus_class = cls if cls and str(cls).lower() != 'none' else None
                
                note = row.get('Note')
                if note and str(note).lower() == 'nan':
                    note = None
                    
                time_str = stop_data['time']
                
                cursor.execute("""
                    INSERT INTO bus_departures 
                    (stop_id, time, operator, type, bus_class, destination, note)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (stop_id, time_str, operator, bus_type, bus_class, last_stop, note))
                
                # Add to JSON
                trips_json.append({
                    'trip_id': str(trip_id),
                    'route_id': str(row.get('Route ID', '')),
                    'stop': stop_name,
                    'arrival_time': time_str,
                    'operator': operator
                })
                
    conn.commit()
    print(f"Processed into SQLite.")
    
    with open(JSON_PATH, 'w') as f:
        json.dump(trips_json, f, indent=2)
    print(f"Exported trips_full.json with {len(trips_json)} rows.")

def main():
    conn = get_db()
    
    try:
        df_full = pd.read_excel(EXCEL_PATH, sheet_name='Trips_Full (Readable)')
    except Exception as e:
        print(f"Error loading Trips_Full (Readable): {e}")
        df_full = pd.DataFrame()

    try:
        df_new = pd.read_excel(EXCEL_PATH, sheet_name='New_Trips')
    except Exception as e:
        print(f"Error loading New_Trips: {e}")
        df_new = pd.DataFrame()

    process_sheets(df_full, df_new, conn)
    
    conn.close()
    print("Database seeded successfully.")

if __name__ == "__main__":
    main()
