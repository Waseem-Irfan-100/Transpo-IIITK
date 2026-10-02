import pandas as pd
import sqlite3
import numpy as np

DB_PATH = 'backend/transpo.db'
EXCEL_PATH = 'data/db_export/transpo_database.xlsx'

def get_db():
    return sqlite3.connect(DB_PATH)

def process_sheet(df, conn):
    # Ensure all NaN are None
    df = df.replace({np.nan: None})
    
    # Sort by Trip ID and Arrival Time to determine destination
    # Assuming Arrival Time can be used to sort stops sequentially
    df = df.sort_values(by=['Trip ID', 'Arrival Time'])
    
    # Pre-calculate destinations for each trip
    trip_destinations = {}
    for trip_id, group in df.groupby('Trip ID'):
        last_stop = group.iloc[-1]['Stop']
        trip_destinations[trip_id] = last_stop

    cursor = conn.cursor()

    for idx, row in df.iterrows():
        stop_name = str(row['Stop']).strip()
        stop_id = stop_name.lower().replace(' ', '_').replace('.', '')
        
        # Insert stop if not exists
        cursor.execute("SELECT id FROM bus_stops WHERE id = ?", (stop_id,))
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO bus_stops (id, name, short_name) VALUES (?, ?, ?)",
                (stop_id, stop_name, stop_name)
            )
        
        # Calculate type and bus_class
        operator = str(row.get('Operator', '')).strip()
        cls = str(row.get('Class', '')).strip()
        
        if cls.lower() == 'private':
            bus_type = 'private'
            bus_class = None
        else:
            bus_type = 'ksrtc'
            bus_class = cls if cls and str(cls).lower() != 'none' else None
            
        destination = trip_destinations.get(row['Trip ID'], '')
        note = row.get('Note')
        if note and str(note).lower() == 'nan':
            note = None
            
        arr_time = str(row['Arrival Time']).strip()
        
        # Skip if no time
        if not arr_time or arr_time.lower() == 'none':
            continue
            
        # Ensure HH:MM format if possible
        if len(arr_time) == 8: # '06:40:00'
            arr_time = arr_time[:5]
            
        cursor.execute("""
            INSERT INTO bus_departures 
            (stop_id, time, operator, type, bus_class, destination, note)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (stop_id, arr_time, operator, bus_type, bus_class, destination, note))
        
    conn.commit()
    print(f"Processed {len(df)} rows.")

def main():
    conn = get_db()
    
    print("Clearing existing data from bus_departures and bus_stops...")
    conn.execute("DELETE FROM bus_departures")
    conn.execute("DELETE FROM bus_stops")
    conn.commit()

    print("Loading Trips_Full (Readable)...")
    try:
        df_full = pd.read_excel(EXCEL_PATH, sheet_name='Trips_Full (Readable)')
        process_sheet(df_full, conn)
    except Exception as e:
        print(f"Error loading Trips_Full (Readable): {e}")

    print("Loading New_Trips...")
    try:
        df_new = pd.read_excel(EXCEL_PATH, sheet_name='New_Trips')
        process_sheet(df_new, conn)
    except Exception as e:
        print(f"Error loading New_Trips: {e}")

    conn.close()
    print("Database seeded successfully.")

if __name__ == "__main__":
    main()
