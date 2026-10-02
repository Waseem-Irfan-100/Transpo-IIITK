import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'transpo2.db')

def create_table():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create the trip_fares table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS trip_fares (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trip_id INTEGER,
        route_number TEXT,
        stop_name TEXT,
        relative_fare REAL,
        UNIQUE(trip_id, stop_name)
    )
    ''')
    
    conn.commit()
    print("Table 'trip_fares' created successfully.")
    
    # Verify the schema
    cursor.execute("PRAGMA table_info(trip_fares);")
    columns = cursor.fetchall()
    print("Columns in trip_fares:")
    for col in columns:
        print(f" - {col[1]} ({col[2]})")
        
    conn.close()

if __name__ == '__main__':
    create_table()
