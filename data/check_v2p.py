import json
with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

print("Trips with Valavoor -> Pala (AM):")
for trip in data['trips']:
    sts = [st for st in data['stop_times'] if st['trip_id']==trip['id']]
    sts.sort(key=lambda x: x['sequence'])
    if not sts: continue
    
    val_idx = next((i for i, st in enumerate(sts) if st['stop_id']=='stop_valavoor'), -1)
    pala_idx = next((i for i, st in enumerate(sts) if st['stop_id']=='stop_pala'), -1)
    
    if val_idx != -1 and pala_idx != -1 and val_idx < pala_idx:
        t = sts[val_idx].get('departure_time')
        if t and '01:00' <= t <= '09:00':
            print(f"{trip['id']} {t} {trip.get('operator')} {trip.get('note')}")
