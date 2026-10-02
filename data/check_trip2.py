import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)
for t in data['trips']:
    if t['id'] == 'trip_002':
        print(f"trip_002: route={t.get('route_id')} op={t.get('operator')} note={t.get('note')}")
        for st in data['stop_times']:
            if st['trip_id'] == 'trip_002':
                print(f"  {st['stop_id']}: {st.get('departure_time')}")
