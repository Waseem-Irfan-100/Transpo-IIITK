import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

for tid in set(st['trip_id'] for st in data['stop_times']):
    sts = [st for st in data['stop_times'] if st['trip_id'] == tid]
    stops = [st['stop_id'] for st in sorted(sts, key=lambda x: x['sequence'])]
    if 'stop_uzhavoor' in stops and 'stop_koothattukulam' in stops:
        u_idx = stops.index('stop_uzhavoor')
        k_idx = stops.index('stop_koothattukulam')
        print(f"{tid} {'Uzhavoor -> Koothattukulam' if u_idx < k_idx else 'Koothattukulam -> Uzhavoor'}")
