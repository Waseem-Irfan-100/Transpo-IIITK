"""
update_route2_times.py
======================
Uses user-confirmed segment durations:
  Valavoor <-> Pala    = 15 mins
  Uzhavoor <-> Valavoor = 10 mins

For every route_2 trip:
- If observed stop = Valavoor: compute Pala (+15), Uzhavoor (-10), Koothattukulam (-45)
- If observed stop = Uzhavoor: compute Valavoor (+10), Pala (+25), Koothattukulam (-35)
- Direction pala_to_koothattukulam: reverse the offsets

Then re-applies destination extensions for route_2 trips with notes:
  Erattupetta: +20 from Pala
  Kottayam LS/private: Ettumanoor+30, Kottayam+60
  Kottayam FP/SFP: Ettumanoor+25, Kottayam+45
  Ranni/Erumely: Ponkunnam+20, Kanjirappally+30, Erumely+55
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
    for fmt in ('%H:%M', '%I:%M %p'):
        try: return datetime.strptime(s.strip(), fmt)
        except: pass
    return None
def add(dt, mins): return dt + timedelta(minutes=mins)

def get_stop_times(trip_id):
    return [st for st in data['stop_times'] if st['trip_id'] == trip_id]

def get_time_for_stop(trip_id, stop_id):
    for st in data['stop_times']:
        if st['trip_id'] == trip_id and st['stop_id'] == stop_id:
            return parse(st.get('departure_time'))
    return None

def upsert_stop_time(trip_id, stop_id, time_str, confidence='estimated', seq=None):
    # Remove existing entry for this trip+stop
    data['stop_times'] = [st for st in data['stop_times']
                          if not (st['trip_id'] == trip_id and st['stop_id'] == stop_id)]
    if seq is None:
        existing = get_stop_times(trip_id)
        seq = max((st.get('sequence', 0) or 0 for st in existing), default=0) + 1
    data['stop_times'].append({
        'trip_id': trip_id,
        'stop_id': stop_id,
        'arrival_time': time_str,
        'departure_time': time_str,
        'time_confidence': confidence,
        'sequence': seq,
    })

def ensure_stop(stop_id, name=None):
    existing = {s['id'] for s in data['stops']}
    if stop_id not in existing:
        name = name or stop_id.replace('stop_','').replace('_',' ').title()
        data['stops'].append({'id': stop_id, 'name': name, 'lat': None, 'lon': None})

# ── Segment durations (confirmed by user) ─────────────────────────────────────
VAL_TO_PALA   = 15   # Valavoor → Pala
UZH_TO_VAL    = 10   # Uzhavoor → Valavoor
UZH_TO_KOOT   = 35   # Uzhavoor → Koothattukulam (from previous data)

# Route_2 stop order (Koothattukulam → Uzhavoor → Valavoor → Pala)
# Offsets from Valavoor (positive = forward, negative = backward)
R2_FROM_VALAVOOR_FORWARD = {
    'stop_koothattukulam': -(UZH_TO_KOOT + UZH_TO_VAL),  # -45
    'stop_uzhavoor':       -UZH_TO_VAL,                   # -10
    'stop_valavoor':        0,
    'stop_pala':            VAL_TO_PALA,                   # +15
}

# ── Process all route_2 trips ─────────────────────────────────────────────────
route2_trips = [t for t in data['trips'] if t.get('route_id') == 'route_2']
print(f"Found {len(route2_trips)} route_2 trips\n")

updated = 0
skipped = 0

for t in route2_trips:
    tid = t['id']
    direction = t.get('direction', '')
    sts = get_stop_times(tid)

    # Find the observed stop & time
    observed_stop = None
    observed_time = None
    for st in sts:
        if st.get('time_confidence') == 'observed' and st.get('departure_time'):
            observed_stop = st['stop_id']
            observed_time = parse(st['departure_time'])
            break

    if not observed_stop or not observed_time:
        # Try any stop with a time
        for st in sts:
            if st.get('departure_time'):
                observed_stop = st['stop_id']
                observed_time = parse(st['departure_time'])
                break

    if not observed_stop or not observed_time:
        print(f"  {tid}: no time found, skip")
        skipped += 1
        continue

    # Get valavoor-relative offset for the observed stop
    if observed_stop not in R2_FROM_VALAVOOR_FORWARD:
        print(f"  {tid}: observed stop {observed_stop} not in route_2 segment map, skip")
        skipped += 1
        continue

    # Compute Valavoor anchor time
    offset_at_observed = R2_FROM_VALAVOOR_FORWARD[observed_stop]
    valavoor_anchor = add(observed_time, -offset_at_observed)

    # Determine stop order based on direction
    if 'pala_to_koothattukulam' in direction or 'koothattukulam' in direction.split('_to_')[-1]:
        # Reverse: Pala → Valavoor → Uzhavoor → Koothattukulam
        stop_sequence = [
            ('stop_pala',            -VAL_TO_PALA),           # -15 from valavoor
            ('stop_valavoor',         0),
            ('stop_uzhavoor',         UZH_TO_VAL),             # +10
            ('stop_koothattukulam',   UZH_TO_VAL + UZH_TO_KOOT), # +45
        ]
    else:
        # Forward: Koothattukulam → Uzhavoor → Valavoor → Pala
        stop_sequence = [
            ('stop_koothattukulam',  -(UZH_TO_KOOT + UZH_TO_VAL)),  # -45
            ('stop_uzhavoor',        -UZH_TO_VAL),                   # -10
            ('stop_valavoor',         0),
            ('stop_pala',             VAL_TO_PALA),                   # +15
        ]

    # Set all 4 core stops
    for seq_num, (stop_id, offset) in enumerate(stop_sequence, start=1):
        t_at_stop = add(valavoor_anchor, offset)
        conf = 'observed' if stop_id == observed_stop else 'estimated'
        upsert_stop_time(tid, stop_id, hhmm(t_at_stop), conf, seq=seq_num)

    updated += 1

print(f"Updated {updated} route_2 trips, skipped {skipped}\n")

# ── Now re-apply destination extensions to route_2 trips that were skipped ───
print("=== Applying destination extensions to newly-timed route_2 trips ===\n")

def get_pala_time(trip_id):
    return get_time_for_stop(trip_id, 'stop_pala')

# Erattupetta (+20 from Pala)
ensure_stop('stop_erattupetta')
print("Erattupetta buses:")
eratt_trips = [t for t in data['trips'] if 'erattupetta' in (t.get('note') or '').lower()]
for t in eratt_trips:
    tid = t['id']
    pala_t = get_pala_time(tid)
    if not pala_t: print(f"  {tid}: still no Pala time"); continue
    upsert_stop_time(tid, 'stop_erattupetta', hhmm(add(pala_t, 20)), 'estimated', seq=90)
    print(f"  {tid}: Erattupetta={hhmm(add(pala_t,20))}")

# Kottayam buses
ensure_stop('stop_ettumanoor')
ensure_stop('stop_kottayam')
print("\nKottayam buses:")
kottayam_trips = [t for t in data['trips'] if 'kottayam' in (t.get('note') or '').lower()]
for t in kottayam_trips:
    tid = t['id']
    pala_t = get_pala_time(tid)
    if not pala_t: print(f"  {tid}: still no Pala time"); continue
    bc = (t.get('bus_class') or '').upper()
    is_fp = 'FP' in bc or 'SFP' in bc or bc in ('SF',)
    ettu_off  = 25 if is_fp else 30
    kotta_off = 45 if is_fp else 60
    upsert_stop_time(tid, 'stop_ettumanoor', hhmm(add(pala_t, ettu_off)), 'estimated', seq=90)
    upsert_stop_time(tid, 'stop_kottayam',   hhmm(add(pala_t, kotta_off)), 'estimated', seq=91)
    print(f"  {tid} ({t.get('operator')} {bc}): Ettumanoor={hhmm(add(pala_t,ettu_off))} Kottayam={hhmm(add(pala_t,kotta_off))}")

# Ranni buses → till Erumely
ensure_stop('stop_ponkunnam')
ensure_stop('stop_kanjirappally')
ensure_stop('stop_erumely')
print("\nRanni buses (till Erumely):")
ranni_kws = ['ranni','erumely, ranni','erumely/ranni','ponkunnam-erumely','ponnkunnam-erumely']
ranni_trips = [t for t in data['trips'] if any(kw in (t.get('note') or '').lower() for kw in ranni_kws)]
for t in ranni_trips:
    tid = t['id']
    if tid in ('trip_003','trip_004'): continue
    pala_t = get_pala_time(tid)
    if not pala_t: print(f"  {tid}: still no Pala time"); continue
    for sid, mins, seq in [('stop_ponkunnam',20,90),('stop_kanjirappally',30,91),('stop_erumely',55,92)]:
        upsert_stop_time(tid, sid, hhmm(add(pala_t, mins)), 'estimated', seq=seq)
    print(f"  {tid}: Ponkunnam={hhmm(add(pala_t,20))} Erumely={hhmm(add(pala_t,55))}")

# ── Save ─────────────────────────────────────────────────────────────────────
data['trips'] = list(trip_map.values())
with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('\n=== Done ===')
print('Stops:', len(data['stops']))
print('Stop-times:', len(data['stop_times']))
