import pandas as pd
from datetime import datetime, timedelta

data = """
6:15 AM (Kottaramattom) → 6:25 AM (Pala Stand) → 6:30 AM (Nechiphuzhoor) → 6:45 AM (Ramapuram)
7:10 AM (Kottaramattom) → 7:20 AM (Pala Stand) → 7:25 AM (Nechiphuzhoor) → 7:40 AM (Ramapuram)
7:30 AM (Kottaramattom) → 7:40 AM (Pala Stand) → 7:45 AM (Nechiphuzhoor) → 8:00 AM (Ramapuram)
8:00 AM (Kottaramattom) → 8:10 AM (Pala Stand) → 8:15 AM (Nechiphuzhoor) → 8:30 AM (Ramapuram)
8:25 AM (Kottaramattom) → 8:35 AM (Pala Stand) → 8:40 AM (Nechiphuzhoor) → 8:55 AM (Ramapuram)
8:40 AM (Kottaramattom) → 8:50 AM (Pala Stand) → 8:55 AM (Nechiphuzhoor) → 9:10 AM (Ramapuram)
9:00 AM (Kottaramattom) → 9:10 AM (Pala Stand) → 9:15 AM (Nechiphuzhoor) → 9:30 AM (Ramapuram)
9:20 AM (Kottaramattom) → 9:30 AM (Pala Stand) → 9:35 AM (Nechiphuzhoor) → 9:50 AM (Ramapuram)
9:35 AM (Kottaramattom) → 9:45 AM (Pala Stand) → 9:50 AM (Nechiphuzhoor) → 10:05 AM (Ramapuram)
9:50 AM (Kottaramattom) → 10:00 AM (Pala Stand) → 10:05 AM (Nechiphuzhoor) → 10:20 AM (Ramapuram)
10:10 AM (Kottaramattom) → 10:20 AM (Pala Stand) → 10:25 AM (Nechiphuzhoor) → 10:40 AM (Ramapuram)
10:40 AM (Kottaramattom) → 10:50 AM (Pala Stand) → 10:55 AM (Nechiphuzhoor) → 11:10 AM (Ramapuram)
10:45 AM (Kottaramattom) → 10:55 AM (Pala Stand) → 11:00 AM (Nechiphuzhoor) → 11:15 AM (Ramapuram)
11:00 AM (Kottaramattom) → 11:10 AM (Pala Stand) → 11:15 AM (Nechiphuzhoor) → 11:30 AM (Ramapuram)
11:10 AM (Kottaramattom) → 11:20 AM (Pala Stand) → 11:25 AM (Nechiphuzhoor) → 11:40 AM (Ramapuram)
11:25 AM (Kottaramattom) → 11:35 AM (Pala Stand) → 11:40 AM (Nechiphuzhoor) → 11:55 AM (Ramapuram)
11:45 AM (Kottaramattom) → 11:55 AM (Pala Stand) → 12:00 PM (Nechiphuzhoor) → 12:15 PM (Ramapuram)
11:50 AM (Kottaramattom) → 12:00 PM (Pala Stand) → 12:05 PM (Nechiphuzhoor) → 12:20 PM (Ramapuram)
12:10 PM (Kottaramattom) → 12:20 PM (Pala Stand) → 12:25 PM (Nechiphuzhoor) → 12:40 PM (Ramapuram)
12:20 PM (Kottaramattom) → 12:30 PM (Pala Stand) → 12:35 PM (Nechiphuzhoor) → 12:50 PM (Ramapuram)
12:30 PM (Kottaramattom) → 12:40 PM (Pala Stand) → 12:45 PM (Nechiphuzhoor) → 1:00 PM (Ramapuram)
12:45 PM (Kottaramattom) → 12:55 PM (Pala Stand) → 1:00 PM (Nechiphuzhoor) → 1:15 PM (Ramapuram)
1:00 PM (Kottaramattom) → 1:10 PM (Pala Stand) → 1:15 PM (Nechiphuzhoor) → 1:30 PM (Ramapuram)
1:25 PM (Kottaramattom) → 1:35 PM (Pala Stand) → 1:40 PM (Nechiphuzhoor) → 1:55 PM (Ramapuram)
1:35 PM (Kottaramattom) → 1:45 PM (Pala Stand) → 1:50 PM (Nechiphuzhoor) → 2:05 PM (Ramapuram)
2:05 PM (Kottaramattom) → 2:15 PM (Pala Stand) → 2:20 PM (Nechiphuzhoor) → 2:35 PM (Ramapuram)
2:15 PM (Kottaramattom) → 2:25 PM (Pala Stand) → 2:30 PM (Nechiphuzhoor) → 2:45 PM (Ramapuram)
2:45 PM (Kottaramattom) → 2:55 PM (Pala Stand) → 3:00 PM (Nechiphuzhoor) → 3:15 PM (Ramapuram)
3:00 PM (Kottaramattom) → 3:10 PM (Pala Stand) → 3:15 PM (Nechiphuzhoor) → 3:30 PM (Ramapuram)
3:15 PM (Kottaramattom) → 3:25 PM (Pala Stand) → 3:30 PM (Nechiphuzhoor) → 3:45 PM (Ramapuram)
3:30 PM (Kottaramattom) → 3:40 PM (Pala Stand) → 3:45 PM (Nechiphuzhoor) → 4:00 PM (Ramapuram)
3:45 PM (Kottaramattom) → 3:55 PM (Pala Stand) → 4:00 PM (Nechiphuzhoor) → 4:15 PM (Ramapuram)
4:00 PM (Kottaramattom) → 4:10 PM (Pala Stand) → 4:15 PM (Nechiphuzhoor) → 4:30 PM (Ramapuram)
4:15 PM (Kottaramattom) → 4:25 PM (Pala Stand) → 4:30 PM (Nechiphuzhoor) → 4:45 PM (Ramapuram)
4:35 PM (Kottaramattom) → 4:45 PM (Pala Stand) → 4:50 PM (Nechiphuzhoor) → 5:05 PM (Ramapuram)
5:00 PM (Kottaramattom) → 5:10 PM (Pala Stand) → 5:15 PM (Nechiphuzhoor) → 5:30 PM (Ramapuram)
5:30 PM (Kottaramattom) → 5:40 PM (Pala Stand) → 5:45 PM (Nechiphuzhoor) → 6:00 PM (Ramapuram)
6:00 PM (Kottaramattom) → 6:10 PM (Pala Stand) → 6:15 PM (Nechiphuzhoor) → 6:30 PM (Ramapuram)
6:15 PM (Kottaramattom) → 6:25 PM (Pala Stand) → 6:30 PM (Nechiphuzhoor) → 6:45 PM (Ramapuram)
6:30 PM (Kottaramattom) → 6:40 PM (Pala Stand) → 6:45 PM (Nechiphuzhoor) → 7:00 PM (Ramapuram)
7:00 PM (Kottaramattom) → 7:10 PM (Pala Stand) → 7:15 PM (Nechiphuzhoor) → 7:30 PM (Ramapuram)
7:15 PM (Kottaramattom) → 7:25 PM (Pala Stand) → 7:30 PM (Nechiphuzhoor) → 7:45 PM (Ramapuram)
8:00 PM (Kottaramattom) → 8:10 PM (Pala Stand) → 8:15 PM (Nechiphuzhoor) → 8:30 PM (Ramapuram)
"""

lines = data.strip().split('\n')
rows = []
trip_counter = 1000

def parse_time(time_str):
    return datetime.strptime(time_str.strip(), "%I:%M %p").strftime("%H:%M")

for line in lines:
    parts = line.split('→')
    if len(parts) >= 4:
        pala_time = parts[0].replace('(Kottaramattom)', '').strip()
        nechi_time = parts[2].replace('(Nechiphuzhoor)', '').strip()
        rama_time = parts[3].replace('(Ramapuram)', '').strip()
        
        try:
            rama_dt = datetime.strptime(rama_time, '%I:%M %p')
            kooth_dt = rama_dt + timedelta(minutes=45)
            kooth_time = kooth_dt.strftime('%H:%M')
        except:
            kooth_time = ""
            
        trip_id = f"trip_{trip_counter}"
        trip_counter += 1
        
        # Pala
        rows.append({
            'Trip ID': trip_id,
            'Route': 'route_1',
            'Operator': 'St Rocky',
            'Class': 'private',
            'Direction': '',
            'Stop': 'Pala',
            'Arrival Time': parse_time(pala_time),
            'Confidence': 'estimated'
        })
        # Nechiphuzhoor
        rows.append({
            'Trip ID': trip_id,
            'Route': 'route_1',
            'Operator': 'St Rocky',
            'Class': 'private',
            'Direction': '',
            'Stop': 'Nechiphuzhoor',
            'Arrival Time': parse_time(nechi_time),
            'Confidence': 'observed'
        })
        # Ramapuram
        rows.append({
            'Trip ID': trip_id,
            'Route': 'route_1',
            'Operator': 'St Rocky',
            'Class': 'private',
            'Direction': '',
            'Stop': 'Ramapuram',
            'Arrival Time': parse_time(rama_time),
            'Confidence': 'estimated'
        })
        # Koothattukulam
        rows.append({
            'Trip ID': trip_id,
            'Route': 'route_1',
            'Operator': 'St Rocky',
            'Class': 'private',
            'Direction': '',
            'Stop': 'Koothattukulam',
            'Arrival Time': kooth_time,
            'Confidence': 'estimated'
        })

df = pd.DataFrame(rows)
excel_path = 'data/db_export/transpo_database.xlsx'
try:
    with pd.ExcelWriter(excel_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
        df.to_excel(writer, sheet_name='New_Trips', index=False)
except FileNotFoundError:
    print(f"File {excel_path} not found. Creating a new one.")
    import os
    os.makedirs('data/db_export', exist_ok=True)
    df.to_excel(excel_path, sheet_name='New_Trips', index=False)
