import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

print("Trips starting before 5:00 AM:")
for trip in data['trips']:
    sts = [st for st in data['stop_times'] if st['trip_id'] == trip['id']]
    sts.sort(key=lambda x: x['sequence'])
    if not sts: continue
    
    t = sts[0].get('departure_time')
    if t and t < '05:00':
        print(f"{trip['id']} {t} {sts[0]['stop_id']} -> {sts[-1]['stop_id']} Op:{trip.get('operator')}")
