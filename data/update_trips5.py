"""
update_trips5.py
================
Fills stop times for route_3 trips (trip_150 to trip_181) going from
Pala → Nechiphuzhoor (observed) → towards Ernakulam/Vytilla.

Reverse of the trip_003 reference pattern:
  Ernakulam 5:45 → Vytilla 5:50 → Thrippunithura 6:10 → Piravom 6:40
  → Koothattukulam 7:00 → Ramapuram 7:20 → Nechiphuzhoor 7:35 → Pala 7:50

Gaps from Nechiphuzhoor (forward towards Ernakulam):
  Pala           = Nech - 15  (bus passes Pala BEFORE Nechiphuzhoor)
  Ramapuram      = Nech + 10
  Koothattukulam = Nech + 35
  Piravom        = Nech + 55
  Thrippunithura = Nech + 85
  Vytilla        = Nech + 105
  Ernakulam      = Nech + 110  (only for trips going to Ernakulam)
"""

import json
from datetime import datetime, timedelta

JSON_PATH = 'data/gtfs_buses.json'
with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

trip_map = {t['id']: t for t in data['trips']}

def hhmm(dt): return dt.strftime('%H:%M')
def parse(s):
    if not s: return None
    for fmt in ('%H:%M','%I:%M %p'):
        try: return datetime.strptime(s.strip(), fmt)
        except: pass
    return None
def add(dt, mins): return dt + timedelta(minutes=mins)

def get_nech(tid):
    for st in data['stop_times']:
        if st['trip_id'] == tid and st['stop_id'] == 'stop_nechiphuzhoor':
            return parse(st.get('departure_time'))
    return None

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

# Target trips: route_3 (and any other route) trips 150-181 going Ernakulam direction
# Also catch any route_1 trips with Vytilla/Ernakulam notes that were missed
ERNAKULAM_KWS = ['vytilla','vyttila','ernakulam','guruvayoor','kozhikode','thrissur','palakkad','kannur','high court']

target_trips = []
for t in data['trips']:
    tid = t['id']
    note_l = (t.get('note') or '').lower()
    route = t.get('route_id','')
    # route_3 trips OR any route_1 trips with Ernakulam-direction notes
    if route in ('route_3', 'route_1') and any(kw in note_l for kw in ERNAKULAM_KWS):
        target_trips.append(t)

print(f'Found {len(target_trips)} trips going Ernakulam direction via Nechiphuzhoor')

updated = 0
skipped = 0
for t in target_trips:
    tid = t['id']
    nech_t = get_nech(tid)
    if not nech_t:
        print(f'  {tid}: no Nechiphuzhoor time, skip')
        skipped += 1
        continue

    note_l = (t.get('note') or '').lower()

    # Pala (before Nechiphuzhoor in this direction)
    upsert(tid, 'stop_pala',            hhmm(add(nech_t, -15)), 'estimated', seq=0)
    # Stops after Nechiphuzhoor going towards Ernakulam
    upsert(tid, 'stop_ramapuram',       hhmm(add(nech_t,  10)), 'estimated', seq=50)
    upsert(tid, 'stop_koothattukulam',  hhmm(add(nech_t,  35)), 'estimated', seq=51)
    upsert(tid, 'stop_piravom',         hhmm(add(nech_t,  55)), 'estimated', seq=52)
    upsert(tid, 'stop_thrippunithura',  hhmm(add(nech_t,  85)), 'estimated', seq=53)
    upsert(tid, 'stop_vytilla',         hhmm(add(nech_t, 105)), 'estimated', seq=54)

    if any(kw in note_l for kw in ['ernakulam','guruvayoor','kozhikode','thrissur','palakkad','kannur']):
        upsert(tid, 'stop_ernakulam',   hhmm(add(nech_t, 110)), 'estimated', seq=55)

    # High Court variant
    if 'high court' in note_l:
        upsert(tid, 'stop_high_court',  hhmm(add(nech_t, 115)), 'estimated', seq=56)

    print(f'  {tid}: Nech={hhmm(nech_t)} Pala={hhmm(add(nech_t,-15))} '
          f'Koot={hhmm(add(nech_t,35))} Vytilla={hhmm(add(nech_t,105))}'
          + (f' Ern={hhmm(add(nech_t,110))}' if any(kw in note_l for kw in ['ernakulam','guruvayoor']) else ''))
    updated += 1

print(f'\nUpdated: {updated}, Skipped: {skipped}')

with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('Stop-times total:', len(data['stop_times']))
