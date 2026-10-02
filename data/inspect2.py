import json
from collections import Counter

with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

trips = data['trips']
st_map = {}
for st in data['stop_times']:
    st_map.setdefault(st['trip_id'], []).append(st)

# Show all unique notes and their count
notes = Counter()
for t in trips:
    n = (t.get('note') or '').strip().lower()
    if n:
        notes[n] += 1

print("=== All unique trip notes ===")
for note, cnt in sorted(notes.items()):
    print(f"  {cnt:3d}x  {note!r}")

# Show specific trips
print("\n=== trips 028, 029, 010 details ===")
for tid in ['trip_010','trip_028','trip_029']:
    t = next((x for x in trips if x['id']==tid), None)
    if not t:
        print(tid + ': NOT FOUND'); continue
    sts = st_map.get(tid,[])
    print(f"\n{tid} | op={t.get('operator')} | note={t.get('note')} | bus_class={t.get('bus_class','')}")
    for st in sts:
        print(f"  {st.get('stop_id',''):35s} dep={st.get('departure_time') or '---':6s}  [{st.get('time_confidence','')}]")

# Show trips with key destinations in notes
print("\n=== Trips by destination keyword in note ===")
keywords = ['kottayam','erattupetta','ranni','ranny','mundak','kumily','thekkady','vagamon','seethathode']
for kw in keywords:
    matched = [t['id'] for t in trips if kw in (t.get('note') or '').lower()]
    print(f"  {kw:20s}: {len(matched)} trips -> {matched[:10]}")
