"""
update_trips6.py
================
1. Fix spelling: vytilla → vyttila everywhere (stop_id, name, route references)
2. Add Ernakulam stop to ALL route_3/Nechiphuzhoor→Ernakulam direction trips
   that currently only go to Vyttila (Thrippunithura+85, Vyttila+105, Ernakulam+110)
3. Sort all trip stop_times by departure_time ascending
   (handles midnight crossover, puts timeless stops at end of their segment)
"""

import json
from datetime import datetime, timedelta

JSON_PATH = 'data/gtfs_buses.json'
with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

# ════════════════════════════════════════════════════════════════════════════
# 1. Fix spelling: vytilla → vyttila everywhere
# ════════════════════════════════════════════════════════════════════════════
print('--- Fixing vyttila spelling ---')
renamed = 0

# Fix in stops list
for s in data['stops']:
    if s['id'] == 'stop_vytilla':
        s['id'] = 'stop_vyttila'
        s['name'] = 'Vyttila Hub'
        renamed += 1
        print('  Renamed stop: stop_vytilla → stop_vyttila')
    elif s.get('name','').lower() in ('vytilla','vytilla hub'):
        s['name'] = 'Vyttila Hub'

# Fix in stop_times
for st in data['stop_times']:
    if st.get('stop_id') == 'stop_vytilla':
        st['stop_id'] = 'stop_vyttila'
        renamed += 1

# Fix in routes directions
for r in data.get('routes', []):
    for dir_key, stops in r.get('directions', {}).items():
        r['directions'][dir_key] = [
            'Vyttila' if s.lower() in ('vytilla','vytilla hub') else s
            for s in stops
        ]

# Fix in trips notes/direction
for t in data['trips']:
    if 'note' in t and t['note']:
        t['note'] = t['note'].replace('Vytilla','Vyttila').replace('vytilla','vyttila')
    if 'direction' in t and t['direction']:
        t['direction'] = t['direction'].replace('vytilla','vyttila')

print(f'  Fixed {renamed} references')

# ════════════════════════════════════════════════════════════════════════════
# 2. Add Ernakulam to ALL route_3 Nechiphuzhoor→Ernakulam direction trips
#    that missed it (only had Vyttila as final stop)
# ════════════════════════════════════════════════════════════════════════════
print('\n--- Adding Ernakulam to all Nechiphuzhoor→Ernakulam direction trips ---')

trip_map = {t['id']: t for t in data['trips']}

def parse(s):
    if not s: return None
    for fmt in ('%H:%M','%I:%M %p'):
        try: return datetime.strptime(s.strip(), fmt)
        except: pass
    return None

def hhmm(dt): return dt.strftime('%H:%M')
def add(dt, mins): return dt + timedelta(minutes=mins)

def get_time(tid, sid):
    for st in data['stop_times']:
        if st['trip_id'] == tid and st['stop_id'] == sid:
            return parse(st.get('departure_time'))
    return None

def has_timed_stop(tid, sid):
    for st in data['stop_times']:
        if st['trip_id'] == tid and st['stop_id'] == sid and st.get('departure_time'):
            return True
    return False

def upsert(tid, sid, time_str, conf='estimated', seq=None):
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

# Ensure stop_ernakulam exists
if not any(s['id'] == 'stop_ernakulam' for s in data['stops']):
    data['stops'].append({'id':'stop_ernakulam','name':'Ernakulam','lat':None,'lon':None})

ERNAKULAM_KWS = ['vyttila','ernakulam','guruvayoor','kozhikode','thrissur','palakkad','kannur']

ern_added = 0
for t in data['trips']:
    tid = t['id']
    note_l = (t.get('note') or '').lower()
    route = t.get('route_id','')

    # Only route_3 trips going Ernakulam direction
    if route not in ('route_3',) or not any(kw in note_l for kw in ERNAKULAM_KWS):
        continue

    nech_t = get_time(tid, 'stop_nechiphuzhoor')
    if not nech_t:
        continue

    # Always ensure Thrippunithura, Vyttila, Ernakulam for these trips
    upsert(tid, 'stop_thrippunithura', hhmm(add(nech_t, 85)),  'estimated', seq=53)
    upsert(tid, 'stop_vyttila',        hhmm(add(nech_t, 105)), 'estimated', seq=54)
    upsert(tid, 'stop_ernakulam',      hhmm(add(nech_t, 110)), 'estimated', seq=55)
    ern_added += 1

print(f'  Ensured Ernakulam for {ern_added} route_3 trips')

# ════════════════════════════════════════════════════════════════════════════
# 3. Sort stop_times for every trip by departure_time ascending
#    - Handles midnight rollover (if time drops by >6h, it's next day)
#    - Stops with no time go to end of sequence
# ════════════════════════════════════════════════════════════════════════════
print('\n--- Sorting stop_times by departure_time for all trips ---')

from collections import defaultdict

# Group by trip
trip_sts = defaultdict(list)
for st in data['stop_times']:
    trip_sts[st['trip_id']].append(st)

BASE_DATE = datetime(2000, 1, 1)  # dummy date for comparison

def sort_key(st, prev_minutes):
    """Returns minutes since start of trip, handling midnight rollover."""
    dep = st.get('departure_time','')
    if not dep:
        return (1, 9999)  # timeless goes to end
    t = parse(dep)
    if t is None:
        return (1, 9999)
    mins = t.hour * 60 + t.minute
    # Handle midnight rollover: if this time is more than 6h before previous, add 24h
    if prev_minutes[0] >= 0 and mins < prev_minutes[0] - 360:
        mins += 1440
    prev_minutes[0] = mins
    return (0, mins)

sorted_count = 0
all_sorted = []
for tid, sts in trip_sts.items():
    prev_minutes = [-1]  # mutable reference for rollover tracking
    # Sort: first pass - sort by time
    timed = [(st, parse(st.get('departure_time',''))) for st in sts]

    # Find first timed entry to anchor rollover
    has_times = [(st, t) for st, t in timed if t is not None]
    no_times  = [st for st, t in timed if t is None]

    if has_times:
        # Sort timed stops, detecting midnight rollover
        def rollover_sort(item):
            st, t = item
            return t.hour * 60 + t.minute if t else 9999

        has_times_sorted = sorted(has_times, key=rollover_sort)

        # Fix midnight rollover: if consecutive time decreases by > 360 min, add 1440
        adjusted = []
        prev_m = -1
        for st, t in has_times_sorted:
            m = t.hour * 60 + t.minute
            if prev_m >= 0 and m < prev_m - 360:
                m += 1440
            adjusted.append((st, m))
            prev_m = m

        # Re-sort with adjusted minutes
        adjusted.sort(key=lambda x: x[1])
        sorted_sts = [st for st, _ in adjusted] + no_times
    else:
        sorted_sts = no_times

    # Reassign sequence numbers
    for i, st in enumerate(sorted_sts, start=1):
        st['sequence'] = i
        all_sorted.append(st)
    sorted_count += 1

data['stop_times'] = all_sorted
print(f'  Sorted {sorted_count} trips')

# ── Save ─────────────────────────────────────────────────────────────────────
with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('\n=== Done ===')
print('Stops:', len(data['stops']))
print('Trips:', len(data['trips']))
print('Stop-times:', len(data['stop_times']))
