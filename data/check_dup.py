import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

for trip in data['trips']:
    tid = trip['id']
    if 'trip_296' <= tid <= 'trip_309' or 'trip_341' <= tid <= 'trip_354':
        t = next((st.get('departure_time') for st in data['stop_times'] if st['trip_id']==tid and st['stop_id']=='stop_valavoor'), None)
        print(f"{tid} {t} Op: {trip.get('operator')}")
