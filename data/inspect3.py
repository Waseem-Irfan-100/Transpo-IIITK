import json

with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

st_map = {}
for st in data['stop_times']:
    st_map.setdefault(st['trip_id'], []).append(st)

trip_map = {t['id']: t for t in data['trips']}

targets = ['trip_127','trip_130','trip_138','trip_150','trip_182',
           'trip_245','trip_255','trip_269']

for tid in targets:
    if tid not in trip_map:
        print(tid + ': NOT FOUND'); continue
    t = trip_map[tid]
    sts = st_map.get(tid, [])
    print(tid + ' | op=' + str(t.get('operator')) + ' | class=' + str(t.get('bus_class','')) + ' | note=' + str(t.get('note','')) + ' | dir=' + str(t.get('direction','')))
    for st in sorted(sts, key=lambda x: x.get('sequence',0)):
        dep = st.get('departure_time') or '---'
        print('  ' + str(st.get('stop_id','')).ljust(28) + ' ' + dep + ' [' + str(st.get('time_confidence','')) + ']')
    print()

# Also show all trips with vytilla/ernakulam/kozhikode notes in route_2
print('=== Route_2 trips going to Vytilla/Ernakulam ===')
kws = ['vytilla','vyttila','ernakulam','guruvayoor','kozhikode','thrissur']
r2_ext = [t for t in data['trips']
          if t.get('route_id') == 'route_2'
          and any(kw in (t.get('note') or '').lower() for kw in kws)]
for t in r2_ext:
    print(t['id'] + ' | ' + str(t.get('note','')))

# Ponkunnam trips
print('\n=== Ponkunnam trips ===')
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if 'ponkunnam' in note and 'erumely' not in note and 'erumeli' not in note:
        print(t['id'] + ' | ' + t.get('operator','') + ' | ' + t.get('note',''))
