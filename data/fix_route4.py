"""
fix_route4.py
=============
Fills the stop sequences for trips 139 to 149 (route_4) which were skipped earlier.
These are Valavoor -> Vyttila/Ernakulam direction trips.
"""

import json
from datetime import datetime, timedelta

JSON_PATH = 'data/gtfs_buses.json'
with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

def hhmm(dt): return dt.strftime('%H:%M')
def parse(s):
    if not s: return None
    for fmt in ('%H:%M','%I:%M %p','%I:%M%p'):
        try: return datetime.strptime(s.strip().upper(), fmt)
        except: pass
    return None
def add(dt, mins): return dt + timedelta(minutes=mins)

def get_time(tid, sid):
    for st in data['stop_times']:
        if st['trip_id'] == tid and st['stop_id'] == sid:
            return parse(st.get('departure_time'))
    return None

def upsert(tid, sid, time_str, conf='estimated', seq=None):
    if not any(s['id'] == sid for s in data['stops']):
        name = sid.replace('stop_','').replace('_',' ').title()
        data['stops'].append({'id':sid, 'name':name, 'lat':None, 'lon':None})
        print(f"  [+] New stop: {sid}")

    data['stop_times'] = [st for st in data['stop_times']
                          if not (st['trip_id'] == tid and st['stop_id'] == sid)]
    if seq is None:
        existing = [st for st in data['stop_times'] if st['trip_id'] == tid]
        seq = max((st.get('sequence',0) or 0 for st in existing), default=0) + 1
    data['stop_times'].append({
        'trip_id': tid, 'stop_id': sid,
        'arrival_time': time_str, 'departure_time': time_str,
        'time_confidence': conf, 'sequence': seq,
    })

print("Fixing route_4 trips (139-149)...")

updated = 0
for tid in [f'trip_{i:03d}' for i in range(139, 150)]:
    t = next((tr for tr in data['trips'] if tr['id'] == tid), None)
    if not t:
        continue
    
    val_t = get_time(tid, 'stop_valavoor')
    if not val_t:
        print(f"  {tid} missing Valavoor time!")
        continue
        
    note_l = (t.get('note') or '').lower()
    
    # Base pattern
    upsert(tid, 'stop_pala',            hhmm(add(val_t, -15)), 'estimated', 0)
    upsert(tid, 'stop_valavoor',        hhmm(val_t),           'observed', 10)
    upsert(tid, 'stop_uzhavoor',        hhmm(add(val_t,  10)), 'estimated', 50)
    upsert(tid, 'stop_monippally',      hhmm(add(val_t,  20)), 'estimated', 51)
    upsert(tid, 'stop_elanji',          hhmm(add(val_t,  30)), 'estimated', 52)
    upsert(tid, 'stop_piravom',         hhmm(add(val_t,  50)), 'estimated', 53)
    upsert(tid, 'stop_thrippunithura',  hhmm(add(val_t,  80)), 'estimated', 54)
    upsert(tid, 'stop_vyttila',         hhmm(add(val_t, 100)), 'estimated', 55)

    if any(kw in note_l for kw in ['ernakulam','guruvayoor','amrutha']):
        upsert(tid, 'stop_ernakulam',   hhmm(add(val_t, 105)), 'estimated', 57)
        
    if 'high court' in note_l:
        upsert(tid, 'stop_high_court',  hhmm(add(val_t, 110)), 'estimated', 56)
        
    if 'amrutha' in note_l:
        upsert(tid, 'stop_amrutha_hospital', hhmm(add(val_t, 125)), 'estimated', 58)

    # Guruvayoor extension
    if 'guruvayoor' in note_l:
        vyt_t = add(val_t, 100)
        upsert(tid, 'stop_varapuzha',      hhmm(add(vyt_t,  20)), 'estimated', 60)
        upsert(tid, 'stop_paravoor_north', hhmm(add(vyt_t,  45)), 'estimated', 61)
        upsert(tid, 'stop_kodungallur',    hhmm(add(vyt_t,  65)), 'estimated', 62)
        upsert(tid, 'stop_triprayar',      hhmm(add(vyt_t, 120)), 'estimated', 63)
        upsert(tid, 'stop_guruvayoor',     hhmm(add(vyt_t, 170)), 'estimated', 64)

    updated += 1
    print(f"  Updated {tid}: Pala={hhmm(add(val_t, -15))} Valavoor={hhmm(val_t)} Vyttila={hhmm(add(val_t, 100))}")

# Sort sequences for these trips
all_sorted = []
for trip_id in set(st['trip_id'] for st in data['stop_times']):
    sts = [st for st in data['stop_times'] if st['trip_id'] == trip_id]
    timed = [(st, parse(st.get('departure_time',''))) for st in sts]
    has_times = [(st, t) for st, t in timed if t is not None]
    no_times  = [st for st, t in timed if t is None]

    if has_times:
        def rollover_sort(item):
            st, t = item
            return t.hour * 60 + t.minute if t else 9999
        has_times_sorted = sorted(has_times, key=rollover_sort)
        
        adjusted = []
        prev_m = -1
        for st, t in has_times_sorted:
            m = t.hour * 60 + t.minute
            if prev_m >= 0 and m < prev_m - 360:
                m += 1440
            adjusted.append((st, m))
            prev_m = m

        adjusted.sort(key=lambda x: x[1])
        sorted_sts = [st for st, _ in adjusted] + no_times
    else:
        sorted_sts = no_times

    for i, st in enumerate(sorted_sts, start=1):
        st['sequence'] = i
        all_sorted.append(st)

data['stop_times'] = all_sorted

with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"\nDone! Updated {updated} trips.")
