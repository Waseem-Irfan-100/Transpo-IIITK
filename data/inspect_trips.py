import json

with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

trips = {t['id']: t for t in data['trips']}
st_map = {}
for st in data['stop_times']:
    st_map.setdefault(st['trip_id'], []).append(st)

targets = [
    'trip_001','trip_002','trip_003','trip_004','trip_005',
    'trip_006','trip_007','trip_008','trip_009','trip_010',
    'trip_093','trip_135'
]
for tid in targets:
    if tid not in trips:
        print(tid + ': NOT FOUND')
        continue
    t = trips[tid]
    sts = sorted(st_map.get(tid, []), key=lambda x: x.get('stop_sequence', 0))
    print(tid + ' | ' + str(t.get('route_id')) + ' | ' + str(t.get('operator')) + ' | ' + str(t.get('direction')) + ' | note:' + str(t.get('note')))
    for st in sts:
        dep = st.get('departure_time') or '---'
        print('   seq' + str(st['stop_sequence']).zfill(2) + ' ' + st['stop_id'].ljust(30) + ' ' + dep + ' [' + str(st.get('time_confidence','')) + ']')
    print()
