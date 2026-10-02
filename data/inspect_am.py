import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

for trip in data['trips']:
    tid = trip['id']
    sts = [st for st in data['stop_times'] if st['trip_id'] == tid]
    sts.sort(key=lambda x: x['sequence'])
    if not sts: continue
    
    first_st = sts[0]
    time_str = first_st.get('departure_time')
    if time_str and time_str < '09:00':
        print(f"{tid} ({trip['route_id']}) {first_st['stop_id']} @ {time_str} - Op: {trip.get('operator')} Note: {trip.get('note')}")
