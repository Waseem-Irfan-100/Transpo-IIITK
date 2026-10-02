import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

for tid in set(st['trip_id'] for st in data['stop_times']):
    sts = [st for st in data['stop_times'] if st['trip_id'] == tid]
    sts.sort(key=lambda x: x['sequence'])
    stops = [st['stop_id'] for st in sts]
    if 'stop_uzhavoor' in stops and 'stop_koothattukulam' in stops:
        k_idx = stops.index('stop_koothattukulam')
        u_idx = stops.index('stop_uzhavoor')
        if u_idx < k_idx:
            beyond = stops[k_idx+1:]
        else:
            beyond = stops[:k_idx]
        if beyond:
            print(f"{tid} has beyond: {beyond}")
