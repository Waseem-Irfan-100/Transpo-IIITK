import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

for trip in data['trips']:
    if 'thrissur' in (trip.get('note') or '').lower() or trip.get('direction') == '3':
        sts = [st for st in data['stop_times'] if st['trip_id']==trip['id'] and st['stop_id']=='stop_nechiphuzhoor']
        if sts:
            print(f"{trip['id']} {sts[0].get('departure_time')} {trip.get('operator')} {trip.get('note')}")
