import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

for st in data['stop_times']:
    if st['stop_id'] == 'stop_valavoor' and st.get('departure_time') == '13:15':
        tid = st['trip_id']
        t = next(t for t in data['trips'] if t['id'] == tid)
        print(f"Found 13:15 at Valavoor in trip {tid} - Operator: {t.get('operator')} Note: {t.get('note')}")
