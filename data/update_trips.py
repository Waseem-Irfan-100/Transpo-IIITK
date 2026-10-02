"""
update_trips.py
===============
1. Update trip_003 (Seethathode KSRTC) with full stop sequence + estimated times
2. Update trip_004 (Pathanamthitta KSRTC) with full stop sequence + estimated times
3. For trips 002-093 on route_1:
   - If stop is nechiphuzhoor: estimate Koothattukulam, Ramapuram from it
   - Fill Pala time from Nechiphuzhoor + 15 min (KSRTC) or private timings
   - For route_3 trips: extend stops beyond Pala
4. Update trip_135 with all observed times given by user

SEGMENT DURATIONS (from previous work):
  Route 1: Koothattukulam -> Ramapuram: 30 min
           Ramapuram -> Nechiphuzhoor:   10 min (KSRTC), 15 min (private)
           Nechiphuzhoor -> Pala:        15 min (KSRTC), 15 min (private)

Route 3 (Ernakulam -> Seethathode/Pathanamthitta) extra segments (KSRTC):
  Ernakulam -> Vytilla:      15 min
  Vytilla -> Thrippunithura: 20 min
  Thrippunithura -> Piravom: 40 min  (via Arakkunnam etc)
  Piravom -> Koothattukulam: 45 min
  Koothattukulam -> Ramapuram: 30 min
  Ramapuram -> Pala:          25 min
  Pala -> Ponkunnam:          35 min
  Ponkunnam -> Kanjirappally: 15 min
  Kanjirappally -> Erumely:   30 min
  Erumely -> Ranny:           30 min
"""

import json
from datetime import datetime, timedelta
from copy import deepcopy

JSON_PATH = 'data/gtfs_buses.json'

with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

# Build mutable maps
trip_map = {t['id']: t for t in data['trips']}
# st_map: trip_id -> list of stop_time dicts (mutable references)
st_map = {}
for st in data['stop_times']:
    st_map.setdefault(st['trip_id'], []).append(st)

def hhmm(dt): return dt.strftime('%H:%M')
def parse(s):
    if not s: return None
    for fmt in ('%H:%M', '%I:%M %p', '%I:%M%p'):
        try: return datetime.strptime(s.strip(), fmt)
        except: pass
    return None
def add(dt, mins): return dt + timedelta(minutes=mins)

def is_ksrtc(op): return op.upper().startswith('KSRTC')

# ── Segment tables ─────────────────────────────────────────────────────────────
# Route 1: from Koothattukulam forward
R1_SEG_KSRTC = {
    'stop_koothattukulam': 0,
    'stop_ramapuram':      30,
    'stop_nechiphuzhoor':   40,   # 30+10
    'stop_pala':           55,   # 40+15
}
R1_SEG_PRIV = {
    'stop_koothattukulam': 0,
    'stop_ramapuram':      30,
    'stop_nechiphuzhoor':   45,   # 30+15
    'stop_pala':           60,   # 45+15
}

# Route 3 extra stops beyond Pala (trip_003 Seethathode)
# Trip 003: Ernakulam -> ... -> Seethathode
# Koothattukulam departure = 07:00 (given)
R3_SEETHATHODE = [
    ('stop_koothattukulam',    0),
    ('stop_ramapuram',        30),
    ('stop_nechiphuzhoor',     40),
    ('stop_pala',             55),
    ('stop_ponkunnam',        90),   # +35
    ('stop_kanjirappally',   105),   # +15
    ('stop_erumely',         135),   # +30
    ('stop_ranny',           165),   # +30
    ('stop_vadasserikkara',  185),   # +20 (new stop)
    ('stop_maniyar',         200),   # +15 (new stop)
    ('stop_chittar',         215),   # +15 (new stop)
    ('stop_seethathode',     235),   # +20 (new stop)
]

# Trip 003 also goes through Ernakulam BEFORE Koothattukulam
# From user: Ernakulam -> Vytilla -> Thrippunithura -> Piravom -> Koothattukulam
# We know Koothattukulam = 07:00, so working backwards for Ernakulam:
# Piravom -> Koothattukulam: 45 min -> Piravom = 06:15
# Thrippunithura -> Piravom: 40 min -> Thrippunithura = 05:35
# Vytilla -> Thrippunithura: 20 min -> Vytilla = 05:15
# Ernakulam -> Vytilla: 15 min -> Ernakulam = 05:00
R3_SEETHATHODE_FULL = [
    ('stop_ernakulam',        -120),  # 05:00
    ('stop_vytilla',          -105),  # 05:15
    ('stop_thrippunithura',    -85),  # 05:35
    ('stop_piravom',           -45),  # 06:15
    ('stop_koothattukulam',      0),  # 07:00 (observed)
    ('stop_ramapuram',          30),
    ('stop_nechiphuzhoor',       40),
    ('stop_pala',               55),
    ('stop_ponkunnam',          90),
    ('stop_kanjirappally',     105),
    ('stop_erumely',           135),
    ('stop_ranny',             165),
    ('stop_vadasserikkara',    185),
    ('stop_maniyar',           200),
    ('stop_chittar',           215),
    ('stop_seethathode',       235),
]

# Trip 004 (Pathanamthitta, Koothattukulam dep = 07:40)
# Ernakulam -> Vytilla -> Thrippunithura -> Nadakkavu -> Arakkunnam ->
# Piravom -> Anchalpetty -> Koothattukulam -> Ramapuram -> Pala ->
# Paika -> Ponkunnam -> Kanjirappally -> Erumely -> Ranny -> Uthimoodu -> Pathanamthitta
R3_PATHANAMTHITTA_FULL = [
    ('stop_ernakulam',        -125),
    ('stop_vytilla',          -110),
    ('stop_thrippunithura',    -90),
    ('stop_nadakkavu',         -75),  # new stop
    ('stop_arakkunnam',        -60),  # new stop
    ('stop_piravom',           -45),
    ('stop_anchalpetty',       -20),  # new stop
    ('stop_koothattukulam',      0),  # 07:40 (observed)
    ('stop_ramapuram',          30),
    ('stop_nechiphuzhoor',       40),
    ('stop_pala',               55),
    ('stop_paika',              70),  # new stop
    ('stop_ponkunnam',          90),
    ('stop_kanjirappally',     105),
    ('stop_erumely',           135),
    ('stop_ranny',             165),
    ('stop_uthimoodu',         185),  # new stop
    ('stop_pathanamthitta',    200),
]

# ── helper: ensure stops exist in stops list ─────────────────────────────────
existing_stop_ids = {s['id'] for s in data['stops']}
def ensure_stop(stop_id, name=None):
    if stop_id not in existing_stop_ids:
        # Derive name from id
        if not name:
            name = stop_id.replace('stop_','').replace('_',' ').title()
        data['stops'].append({'id': stop_id, 'name': name, 'lat': None, 'lon': None})
        existing_stop_ids.add(stop_id)
        print(f'  [+] Added new stop: {stop_id} = {name}')

# ── helper: replace stop_times for a trip ───────────────────────────────────
def set_stop_times(trip_id, sequence, anchor_time, confidence_map=None):
    """
    sequence: list of (stop_id, offset_minutes)
    anchor_time: datetime for offset=0
    confidence_map: {stop_id: 'observed'} override (default = 'estimated')
    """
    if confidence_map is None:
        confidence_map = {}
    # Remove existing stop_times for this trip
    data['stop_times'] = [st for st in data['stop_times'] if st['trip_id'] != trip_id]
    for seq_num, (stop_id, offset) in enumerate(sequence, start=1):
        ensure_stop(stop_id)
        t = add(anchor_time, offset)
        conf = confidence_map.get(stop_id, 'estimated')
        data['stop_times'].append({
            'trip_id': trip_id,
            'stop_id': stop_id,
            'arrival_time':   hhmm(t),
            'departure_time': hhmm(t),
            'time_confidence': conf,
        })
    print(f'  Set {len(sequence)} stop_times for {trip_id}')

# ═══════════════════════════════════════════════════════════════════════════════
# 1. trip_003  Seethathode  (Koothattukulam departs 07:00)
# ═══════════════════════════════════════════════════════════════════════════════
print('--- trip_003 (Seethathode, dep Koothattukulam 07:00) ---')
anchor = parse('07:00')
set_stop_times('trip_003', R3_SEETHATHODE_FULL, anchor,
               {'stop_koothattukulam': 'observed'})
trip_map['trip_003']['route_id'] = 'route_3'
trip_map['trip_003']['direction'] = 'ernakulam_to_seethathode'

# ═══════════════════════════════════════════════════════════════════════════════
# 2. trip_004  Pathanamthitta  (Koothattukulam departs 07:40)
# ═══════════════════════════════════════════════════════════════════════════════
print('--- trip_004 (Pathanamthitta, dep Koothattukulam 07:40) ---')
anchor = parse('07:40')
set_stop_times('trip_004', R3_PATHANAMTHITTA_FULL, anchor,
               {'stop_koothattukulam': 'observed'})
trip_map['trip_004']['route_id'] = 'route_3'
trip_map['trip_004']['direction'] = 'ernakulam_to_pathanamthitta'

# ═══════════════════════════════════════════════════════════════════════════════
# 3. Fill intermediate stop_times for trip_002 through trip_093
#    Rules:
#    - If origin observed stop = Koothattukulam: compute forward
#    - If origin observed stop = Nechiphuzhoor: back-compute Koothattukulam & Ramapuram, forward Pala
#    - Skip trip_003, trip_004 (already handled above)
# ═══════════════════════════════════════════════════════════════════════════════
print('\n--- Filling intermediate stops for trip_002 to trip_093 ---')

# Rebuild st_map after trip_003/004 changes
st_map = {}
for st in data['stop_times']:
    st_map.setdefault(st['trip_id'], []).append(st)

ROUTE1_STOPS = ['stop_koothattukulam','stop_ramapuram','stop_nechiphuzhoor','stop_pala']

updated = 0
for trip_id in [f'trip_{n:03d}' for n in range(2, 94)]:
    if trip_id in ('trip_003', 'trip_004'):
        continue  # already done
    if trip_id not in trip_map:
        continue
    t = trip_map[trip_id]
    sts = st_map.get(trip_id, [])
    if not sts:
        continue

    op = t.get('operator','')
    ksrtc = is_ksrtc(op)
    segs = R1_SEG_KSRTC if ksrtc else R1_SEG_PRIV

    # Find which stop has an observed departure_time
    observed_stop = None
    observed_time = None
    for st in sts:
        if st.get('departure_time'):
            observed_stop = st['stop_id']
            observed_time = parse(st['departure_time'])
            break

    if not observed_stop or not observed_time:
        continue

    # Compute anchor = time at Koothattukulam
    offset_at_observed = segs.get(observed_stop, 0)
    koot_anchor = add(observed_time, -offset_at_observed)

    # Build full stop_time list for route_1
    new_sts = []
    for seq, stop_id in enumerate(ROUTE1_STOPS, start=1):
        t_at_stop = add(koot_anchor, segs[stop_id])
        conf = 'observed' if stop_id == observed_stop else 'estimated'
        new_sts.append({
            'trip_id': trip_id,
            'stop_id': stop_id,
            'arrival_time':    hhmm(t_at_stop),
            'departure_time':  hhmm(t_at_stop),
            'time_confidence': conf,
        })

    # Remove old, add new
    data['stop_times'] = [st for st in data['stop_times'] if st['trip_id'] != trip_id]
    data['stop_times'].extend(new_sts)
    updated += 1

print(f'  Updated {updated} trips with full route_1 stop sequences')

# ═══════════════════════════════════════════════════════════════════════════════
# 4. trip_135  (Valavoor 19:40 observed, full route_4 with observed times)
#
# User provided:
# 17:40 Vytilla Hub -> 18:00 Thrippunithura -> 18:40 Piravom -> 18:55 Elanji ->
# 19:10 Monippally -> 19:25 Uzhavoor -> 19:40 Valavoor -> 19:55 Pala ->
# 20:30 Ponkunnam -> 20:45 Kanjirappally -> 21:15 Erumely
# ═══════════════════════════════════════════════════════════════════════════════
print('\n--- trip_135 (Valavoor 19:40, full observed route) ---')

TRIP135_STOPS = [
    ('stop_vytilla',          '17:40', 'observed'),
    ('stop_thrippunithura',   '18:00', 'observed'),
    ('stop_piravom',          '18:40', 'observed'),
    ('stop_elanji',           '18:55', 'observed'),
    ('stop_monippally',       '19:10', 'observed'),
    ('stop_uzhavoor',         '19:25', 'observed'),
    ('stop_valavoor',         '19:40', 'observed'),
    ('stop_pala',             '19:55', 'observed'),
    ('stop_ponkunnam',        '20:30', 'observed'),
    ('stop_kanjirappally',    '20:45', 'observed'),
    ('stop_erumely',          '21:15', 'observed'),
]

data['stop_times'] = [st for st in data['stop_times'] if st['trip_id'] != 'trip_135']
for seq, (stop_id, dep_time, conf) in enumerate(TRIP135_STOPS, start=1):
    ensure_stop(stop_id)
    data['stop_times'].append({
        'trip_id':  'trip_135',
        'stop_id':  stop_id,
        'arrival_time':   dep_time,
        'departure_time': dep_time,
        'time_confidence': conf,
    })
trip_map['trip_135']['route_id'] = 'route_4'
trip_map['trip_135']['direction'] = 'ernakulam_to_erumely_via_valavoor'
print('  Set 11 observed stop_times for trip_135')

# ── Save ─────────────────────────────────────────────────────────────────────
# Sync trip_map changes back to trips list
data['trips'] = list(trip_map.values())

with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('\nDone! Summary:')
print('  Stops:', len(data['stops']))
print('  Trips:', len(data['trips']))
print('  Stop-times:', len(data['stop_times']))
