import json
from datetime import datetime, timedelta

with open('app/trips_full.json', 'r') as f:
    data = json.load(f)

trips = {}
for row in data:
    tid = row['trip_id']
    if tid not in trips:
        trips[tid] = []
    trips[tid].append(row)

new_data = []
for tid, rows in trips.items():
    rows.sort(key=lambda x: x['arrival_time'] if x['arrival_time'] else '23:59')
    new_data.extend(rows)
    
    last_row = rows[-1]
    note = (last_row.get('note') or '').lower()
    last_time = last_row['arrival_time']
    if not last_time:
        continue
        
    try:
        dt = datetime.strptime(last_time, '%H:%M')
    except:
        continue
        
    def add_stop(name, mins, current_dt):
        new_dt = current_dt + timedelta(minutes=mins)
        new_row = last_row.copy()
        new_row['stop'] = name
        new_row['arrival_time'] = new_dt.strftime('%H:%M')
        new_row['confidence'] = 'estimated'
        new_data.append(new_row)
        return new_dt
        
    # Extensions
    if 'kottayam' in note:
        dt = add_stop('Ettumanoor', 30, dt)
        dt = add_stop('Kottayam', 30, dt)
    elif 'kumily' in note or 'thekkady' in note:
        dt = add_stop('Ponkunnam', 45, dt)
        dt = add_stop('Kanjirapally', 15, dt)
        dt = add_stop('Mundakayam', 20, dt)
        dt = add_stop('Peermade', 40, dt)
        dt = add_stop('Kumily', 30, dt)
    elif 'thulapall' in note:
        dt = add_stop('Ponkunnam', 45, dt)
        dt = add_stop('Erumely', 30, dt)
        dt = add_stop('Thulapally', 30, dt)
    elif 'erumely' in note or 'erumeli' in note:
        dt = add_stop('Ponkunnam', 45, dt)
        dt = add_stop('Erumely', 30, dt)
        if 'ranni' in note:
            dt = add_stop('Ranni', 30, dt)
    elif 'pathanamthitta' in note:
        dt = add_stop('Ponkunnam', 45, dt)
        dt = add_stop('Erumely', 30, dt)
        dt = add_stop('Ranni', 30, dt)
        dt = add_stop('Pathanamthitta', 30, dt)
    elif 'vagamon' in note:
        dt = add_stop('Bharananganam', 15, dt)
        dt = add_stop('Erattupetta', 15, dt)
        dt = add_stop('Teekoy', 15, dt)
        dt = add_stop('Vagamon', 45, dt)
        if 'kattapana' in note:
            dt = add_stop('Elappara', 30, dt)
            dt = add_stop('Kattappana', 45, dt)
    elif 'erattupetta' in note:
        dt = add_stop('Bharananganam', 15, dt)
        dt = add_stop('Erattupetta', 15, dt)
    elif 'mundakayam' in note:
        dt = add_stop('Ponkunnam', 45, dt)
        dt = add_stop('Kanjirapally', 15, dt)
        dt = add_stop('Mundakayam', 20, dt)
    elif 'seethathod' in note:
        dt = add_stop('Ponkunnam', 45, dt)
        dt = add_stop('Erumely', 30, dt)
        dt = add_stop('Ranni', 30, dt)
        dt = add_stop('Pathanamthitta', 30, dt)
        dt = add_stop('Seethathodu', 45, dt)

with open('app/trips_full.json', 'w') as f:
    json.dump(new_data, f, indent=2)
print('Done extending routes!')
