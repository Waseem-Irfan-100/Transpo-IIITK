"""
update_trips2.py
================
Applies all user-specified trip updates:

1. trip_003 - Seethathode FP: full map with user-provided times (Nechiphuzhoor=observed)
2. trip_004 - Pathanamthitta LS: full map with user-provided times (Nechiphuzhoor=observed)
3. trip_010 - Add Kottayam 08:00
4. trip_028 - Add Kottayam (+45 from Pala)
5. trip_029 - Kumily LS: full map with user-provided times (Nechiphuzhoor=observed)
6. Erattupetta buses: add stop_erattupetta = Pala + 20 mins
7. Kottayam buses: LS/private -> Ettumanoor+30, Kottayam+60; FP/SFP -> Ettumanoor+25, Kottayam+45
8. Ranni buses: extend to Ponkunnam+20, Kanjirappally+30, Erumely+55 from Pala (trip_003 gaps, no Paika)
9. Seethathode bus trip_014: apply same gap pattern as trip_003
10. Mundakkayam buses: apply trip_029 gaps from Pala (via Paika pattern)
11. Kumily/Thekkady buses: apply trip_029 full gap pattern (Kumily = Thekkady time)

KEY RULES:
- Nechiphuzhoor and Valavoor times = observed
- Everything else = estimated
- Only define what user explicitly specified - leave unknown stops blank
- Kumily and Thekkady are twin stops (same time)
"""

import json
from datetime import datetime, timedelta

JSON_PATH = 'data/gtfs_buses.json'

with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

trip_map = {t['id']: t for t in data['trips']}
st_map = {}
for st in data['stop_times']:
    st_map.setdefault(st['trip_id'], []).append(st)

def hhmm(dt): return dt.strftime('%H:%M')
def parse(s):
    if not s: return None
    for fmt in ('%H:%M', '%I:%M %p', '%I:%M%p', '%H:%M:%S'):
        try: return datetime.strptime(s.strip(), fmt)
        except: pass
    return None
def add(dt, mins): return dt + timedelta(minutes=mins)
def is_ksrtc(op): return op.upper().startswith('KSRTC')

existing_stop_ids = {s['id'] for s in data['stops']}

def ensure_stop(stop_id, name=None):
    if stop_id not in existing_stop_ids:
        if not name:
            name = stop_id.replace('stop_','').replace('_',' ').title()
        data['stops'].append({'id': stop_id, 'name': name, 'lat': None, 'lon': None})
        existing_stop_ids.add(stop_id)
        print(f'  [+] New stop: {stop_id}')

def clear_stop_times(trip_id):
    data['stop_times'] = [st for st in data['stop_times'] if st['trip_id'] != trip_id]

def get_stop_times(trip_id):
    return [st for st in data['stop_times'] if st['trip_id'] == trip_id]

def get_pala_time(trip_id):
    """Return parsed Pala departure time for a trip, or None."""
    for st in data['stop_times']:
        if st['trip_id'] == trip_id and st['stop_id'] == 'stop_pala':
            return parse(st.get('departure_time'))
    return None

def add_stop_time(trip_id, stop_id, time_str, confidence='estimated', seq=None):
    ensure_stop(stop_id)
    # Find max sequence in existing
    existing = get_stop_times(trip_id)
    if seq is None:
        seq = max((st.get('sequence', 0) or 0 for st in existing), default=0) + 1
    data['stop_times'].append({
        'trip_id': trip_id,
        'stop_id': stop_id,
        'arrival_time': time_str,
        'departure_time': time_str,
        'time_confidence': confidence,
        'sequence': seq,
    })

def set_full_stop_times(trip_id, entries):
    """
    entries: list of (stop_id, time_str_or_None, confidence)
    Only adds stops with a time. Stops with None time are skipped (left blank per user rule).
    """
    clear_stop_times(trip_id)
    seq = 1
    for stop_id, time_str, confidence in entries:
        ensure_stop(stop_id)
        data['stop_times'].append({
            'trip_id': trip_id,
            'stop_id': stop_id,
            'arrival_time': time_str or '',
            'departure_time': time_str or '',
            'time_confidence': confidence if time_str else 'unknown',
            'sequence': seq,
        })
        seq += 1


# ═══════════════════════════════════════════════════════════════════════════════
# 1. trip_003 - Seethathode FP
#    Nechiphuzhoor 7:35 = OBSERVED, all others = estimated
# ═══════════════════════════════════════════════════════════════════════════════
print('--- trip_003 Seethathode FP ---')
set_full_stop_times('trip_003', [
    ('stop_ernakulam',       '05:45', 'estimated'),
    ('stop_vytilla',         '05:50', 'estimated'),
    ('stop_thrippunithura',  '06:10', 'estimated'),
    ('stop_piravom',         '06:40', 'estimated'),
    ('stop_koothattukulam',  '07:00', 'estimated'),
    ('stop_ramapuram',       '07:20', 'estimated'),
    ('stop_nechiphuzhoor',    '07:35', 'observed'),
    ('stop_pala',            '07:50', 'estimated'),
    ('stop_ponkunnam',       '08:10', 'estimated'),
    ('stop_kanjirappally',   '08:20', 'estimated'),
    ('stop_erumely',         '08:45', 'estimated'),
    ('stop_ranny',           '09:15', 'estimated'),
    ('stop_vadasserikkara',  '09:40', 'estimated'),
    ('stop_maniyar',         '10:10', 'estimated'),
    ('stop_chittar',         '10:20', 'estimated'),
    ('stop_seethathode',     '10:30', 'estimated'),
])
trip_map['trip_003']['direction'] = 'ernakulam_to_seethathode'
trip_map['trip_003']['bus_class'] = 'FP'
print('  Done: 16 stops')

# ═══════════════════════════════════════════════════════════════════════════════
# 2. trip_004 - Pathanamthitta LS
#    Nechiphuzhoor 8:10 = OBSERVED, all others = estimated
#    (Erumely = 9:50, ignoring the duplicate "10:20" in user message)
# ═══════════════════════════════════════════════════════════════════════════════
print('--- trip_004 Pathanamthitta LS ---')
set_full_stop_times('trip_004', [
    ('stop_ernakulam',       '06:00', 'estimated'),
    ('stop_vytilla',         '06:05', 'estimated'),
    ('stop_thrippunithura',  '06:25', 'estimated'),
    ('stop_nadakkavu',       '06:35', 'estimated'),
    ('stop_arakkunnam',      '06:50', 'estimated'),
    ('stop_piravom',         '07:00', 'estimated'),
    ('stop_anchalpetty',     '07:15', 'estimated'),
    ('stop_koothattukulam',  '07:30', 'estimated'),
    ('stop_ramapuram',       '08:00', 'estimated'),
    ('stop_nechiphuzhoor',    '08:10', 'observed'),
    ('stop_pala',            '08:25', 'estimated'),
    ('stop_paika',           '08:40', 'estimated'),
    ('stop_ponkunnam',       '09:00', 'estimated'),
    ('stop_kanjirappally',   '09:15', 'estimated'),
    ('stop_erumely',         '09:50', 'estimated'),
    ('stop_ranny',           '10:15', 'estimated'),
    ('stop_uthimoodu',       '10:35', 'estimated'),
    ('stop_pathanamthitta',  '10:50', 'estimated'),
])
trip_map['trip_004']['direction'] = 'ernakulam_to_pathanamthitta'
trip_map['trip_004']['bus_class'] = 'LS'
print('  Done: 18 stops')

# ═══════════════════════════════════════════════════════════════════════════════
# 3. trip_029 - Kumily LS (Nechiphuzhoor 9:42 = OBSERVED)
#    Stops without given times (Chottanikara, Vettikkal, Piravom, Anchalpetty)
#    are included in sequence with empty times per user rule
# ═══════════════════════════════════════════════════════════════════════════════
print('--- trip_029 Kumily LS ---')
set_full_stop_times('trip_029', [
    ('stop_ernakulam',       '07:30', 'estimated'),
    ('stop_vytilla',         '07:35', 'estimated'),
    ('stop_thrippunithura',  '07:55', 'estimated'),
    ('stop_thiruvankulam',   '08:00', 'estimated'),
    ('stop_chottanikara',    None,    'unknown'),
    ('stop_vettikkal',       None,    'unknown'),
    ('stop_piravom',         None,    'unknown'),
    ('stop_anchalpetty',     None,    'unknown'),
    ('stop_koothattukulam',  '09:00', 'estimated'),
    ('stop_ramapuram',       '09:30', 'estimated'),
    ('stop_nechiphuzhoor',    '09:42', 'observed'),
    ('stop_pala',            '09:50', 'estimated'),
    ('stop_paika',           '10:20', 'estimated'),
    ('stop_ponkunnam',       '10:50', 'estimated'),
    ('stop_kanjirappally',   '11:10', 'estimated'),
    ('stop_mundakkayam',     '11:40', 'estimated'),
    ('stop_peruvanthanam',   '11:50', 'estimated'),
    ('stop_kuttikkanam',     '12:10', 'estimated'),
    ('stop_peermedu',        '12:25', 'estimated'),
    ('stop_vandiperiyar',    '12:50', 'estimated'),
    ('stop_kumily',          '13:25', 'estimated'),
])
trip_map['trip_029']['bus_class'] = 'LS'
trip_map['trip_029']['direction'] = 'ernakulam_to_kumily'
print('  Done: 21 stops (some with blank times)')

# Ensure all new stops exist
for sid in ['stop_thiruvankulam','stop_chottanikara','stop_vettikkal',
            'stop_mundakkayam','stop_peruvanthanam','stop_kuttikkanam',
            'stop_peermedu','stop_vandiperiyar','stop_kumily']:
    ensure_stop(sid)

# ═══════════════════════════════════════════════════════════════════════════════
# 4. trip_010 - Add Kottayam 08:00 (St Thomas, private -> Ettumanoor first)
#    Pala = 07:15 (estimated), Ettumanoor = Pala+30 = 07:45, Kottayam = 08:00 (user given)
# ═══════════════════════════════════════════════════════════════════════════════
print('--- trip_010 Kottayam stop ---')
ensure_stop('stop_ettumanoor')
ensure_stop('stop_kottayam')
# Remove any existing kottayam stop_times for this trip
data['stop_times'] = [st for st in data['stop_times']
                      if not (st['trip_id']=='trip_010' and st['stop_id'] in ('stop_ettumanoor','stop_kottayam'))]
pala_t = get_pala_time('trip_010')  # 07:15
if pala_t:
    data['stop_times'].append({
        'trip_id': 'trip_010', 'stop_id': 'stop_ettumanoor',
        'arrival_time': hhmm(add(pala_t, 30)), 'departure_time': hhmm(add(pala_t, 30)),
        'time_confidence': 'estimated', 'sequence': 90,
    })
data['stop_times'].append({
    'trip_id': 'trip_010', 'stop_id': 'stop_kottayam',
    'arrival_time': '08:00', 'departure_time': '08:00',
    'time_confidence': 'estimated', 'sequence': 91,
})
print('  Added Ettumanoor+Kottayam 08:00')

# ═══════════════════════════════════════════════════════════════════════════════
# 5. trip_028 - Add Kottayam (+45 from Pala) - KSRTC (no class = standard)
#    Pala = 09:55, Kottayam = 09:55 + 45 = 10:40
#    For KSRTC plain/LS: Ettumanoor = Pala+30 = 10:25, Kottayam = Pala+60... 
#    But user said +45 for trip_028 specifically. Treat as special override.
# ═══════════════════════════════════════════════════════════════════════════════
print('--- trip_028 Kottayam +45 ---')
ensure_stop('stop_ettumanoor')
ensure_stop('stop_kottayam')
data['stop_times'] = [st for st in data['stop_times']
                      if not (st['trip_id']=='trip_028' and st['stop_id'] in ('stop_ettumanoor','stop_kottayam'))]
pala_t = get_pala_time('trip_028')  # 09:55
if pala_t:
    data['stop_times'].append({
        'trip_id': 'trip_028', 'stop_id': 'stop_kottayam',
        'arrival_time': hhmm(add(pala_t, 45)), 'departure_time': hhmm(add(pala_t, 45)),
        'time_confidence': 'estimated', 'sequence': 90,
    })
print('  Added Kottayam ' + hhmm(add(pala_t, 45)) if pala_t else '  Pala time not found!')

# ═══════════════════════════════════════════════════════════════════════════════
# 6. All KOTTAYAM-note buses
#    LS & private: Ettumanoor = Pala+30, Kottayam = Pala+60
#    FP & SFP:     Ettumanoor = Pala+25, Kottayam = Pala+45
#    Skip trip_010 (already done), trip_028 (done above)
# ═══════════════════════════════════════════════════════════════════════════════
print('--- Kottayam buses ---')
ensure_stop('stop_ettumanoor')
ensure_stop('stop_kottayam')

kottayam_trips = [t for t in data['trips']
                  if 'kottayam' in (t.get('note') or '').lower()
                  and t['id'] not in ('trip_010','trip_028')]

for t in kottayam_trips:
    tid = t['id']
    pala_t = get_pala_time(tid)
    if not pala_t:
        print(f'  {tid}: no Pala time, skip')
        continue
    bc = (t.get('bus_class') or '').upper()
    op = (t.get('operator') or '').upper()
    is_fp_sfp = 'FP' in bc or 'SFP' in bc or bc in ('SF','SFP')
    ettu_offset  = 25 if is_fp_sfp else 30
    kotta_offset = 45 if is_fp_sfp else 60
    # Remove old entries
    data['stop_times'] = [st for st in data['stop_times']
                          if not (st['trip_id']==tid and st['stop_id'] in ('stop_ettumanoor','stop_kottayam'))]
    data['stop_times'].append({
        'trip_id': tid, 'stop_id': 'stop_ettumanoor',
        'arrival_time': hhmm(add(pala_t, ettu_offset)),
        'departure_time': hhmm(add(pala_t, ettu_offset)),
        'time_confidence': 'estimated', 'sequence': 90,
    })
    data['stop_times'].append({
        'trip_id': tid, 'stop_id': 'stop_kottayam',
        'arrival_time': hhmm(add(pala_t, kotta_offset)),
        'departure_time': hhmm(add(pala_t, kotta_offset)),
        'time_confidence': 'estimated', 'sequence': 91,
    })
    print(f'  {tid} ({t.get("operator")} {bc}): Ettumanoor={hhmm(add(pala_t,ettu_offset))} Kottayam={hhmm(add(pala_t,kotta_offset))}')

# ═══════════════════════════════════════════════════════════════════════════════
# 7. ERATTUPETTA buses: add stop_erattupetta = Pala + 20
# ═══════════════════════════════════════════════════════════════════════════════
print('--- Erattupetta buses (+20 from Pala) ---')
ensure_stop('stop_erattupetta')

erattupetta_trips = [t for t in data['trips']
                     if 'erattupetta' in (t.get('note') or '').lower()]
for t in erattupetta_trips:
    tid = t['id']
    pala_t = get_pala_time(tid)
    if not pala_t:
        print(f'  {tid}: no Pala time, skip')
        continue
    data['stop_times'] = [st for st in data['stop_times']
                          if not (st['trip_id']==tid and st['stop_id']=='stop_erattupetta')]
    data['stop_times'].append({
        'trip_id': tid, 'stop_id': 'stop_erattupetta',
        'arrival_time': hhmm(add(pala_t, 20)),
        'departure_time': hhmm(add(pala_t, 20)),
        'time_confidence': 'estimated', 'sequence': 90,
    })
    print(f'  {tid}: Erattupetta={hhmm(add(pala_t,20))}')

# ═══════════════════════════════════════════════════════════════════════════════
# 8. RANNI buses: define till Erumely only
#    Gaps from trip_003 (no Paika): Ponkunnam+20, Kanjirappally+30, Erumely+55
# ═══════════════════════════════════════════════════════════════════════════════
print('--- Ranni buses (till Erumely) ---')
ensure_stop('stop_ponkunnam')
ensure_stop('stop_kanjirappally')
ensure_stop('stop_erumely')

ranni_trips = [t for t in data['trips']
               if any(kw in (t.get('note') or '').lower()
                      for kw in ['ranni','erumely, ranni','erumely/ranni',
                                 'ponkunnam-erumely','ponnkunnam-erumely'])]
for t in ranni_trips:
    tid = t['id']
    if tid in ('trip_003','trip_004'):
        continue  # already fully set
    pala_t = get_pala_time(tid)
    if not pala_t:
        print(f'  {tid}: no Pala time, skip')
        continue
    for sid in ('stop_ponkunnam','stop_kanjirappally','stop_erumely'):
        data['stop_times'] = [st for st in data['stop_times']
                              if not (st['trip_id']==tid and st['stop_id']==sid)]
    offsets = [('stop_ponkunnam', 20), ('stop_kanjirappally', 30), ('stop_erumely', 55)]
    for seq_offset, (sid, mins) in enumerate(offsets, start=90):
        data['stop_times'].append({
            'trip_id': tid, 'stop_id': sid,
            'arrival_time': hhmm(add(pala_t, mins)),
            'departure_time': hhmm(add(pala_t, mins)),
            'time_confidence': 'estimated', 'sequence': seq_offset,
        })
    print(f'  {tid}: Ponkunnam={hhmm(add(pala_t,20))} Kanjirappally={hhmm(add(pala_t,30))} Erumely={hhmm(add(pala_t,55))}')

# ═══════════════════════════════════════════════════════════════════════════════
# 9. SEETHATHODE trip_014: apply same gap pattern as trip_003 from Pala
#    Pala -> Ponkunnam+20 -> Kanjirappally+30 -> Erumely+55 -> Ranny+85
#    -> Vadasserikkara+110 -> Maniyar+140 -> Chittar+150 -> Seethathode+160
# ═══════════════════════════════════════════════════════════════════════════════
print('--- trip_014 Seethathode (pattern from trip_003) ---')
ensure_stop('stop_seethathode')
seethathode_offsets = [
    ('stop_ponkunnam',      20),
    ('stop_kanjirappally',  30),
    ('stop_erumely',        55),
    ('stop_ranny',          85),
    ('stop_vadasserikkara', 110),
    ('stop_maniyar',        140),
    ('stop_chittar',        150),
    ('stop_seethathode',    160),
]
pala_t = get_pala_time('trip_014')
if pala_t:
    for sid, _ in seethathode_offsets:
        data['stop_times'] = [st for st in data['stop_times']
                              if not (st['trip_id']=='trip_014' and st['stop_id']==sid)]
    for seq_off, (sid, mins) in enumerate(seethathode_offsets, start=90):
        data['stop_times'].append({
            'trip_id': 'trip_014', 'stop_id': sid,
            'arrival_time': hhmm(add(pala_t, mins)),
            'departure_time': hhmm(add(pala_t, mins)),
            'time_confidence': 'estimated', 'sequence': seq_off,
        })
    print(f'  trip_014: 8 stops added from Pala {hhmm(pala_t)}')
else:
    print('  trip_014: no Pala time found')

# ═══════════════════════════════════════════════════════════════════════════════
# 10. MUNDAKKAYAM buses: apply trip_029 gap pattern from Pala
#    Gaps (from trip_029):
#    Paika+30, Ponkunnam+60, Kanjirappally+80, Mundakkayam+110
#    (Peruvanthanam/Kuttikkanam/etc only for Kumily buses)
# ═══════════════════════════════════════════════════════════════════════════════
print('--- Mundakkayam buses ---')
ensure_stop('stop_paika')
ensure_stop('stop_mundakkayam')

mundak_offsets = [
    ('stop_paika',          30),
    ('stop_ponkunnam',      60),
    ('stop_kanjirappally',  80),
    ('stop_mundakkayam',   110),
]

mundak_trips = [t for t in data['trips']
                if 'mundak' in (t.get('note') or '').lower()
                and t['id'] != 'trip_029']  # trip_029 already done

for t in mundak_trips:
    tid = t['id']
    pala_t = get_pala_time(tid)
    if not pala_t:
        print(f'  {tid}: no Pala time, skip')
        continue
    for sid, _ in mundak_offsets:
        data['stop_times'] = [st for st in data['stop_times']
                              if not (st['trip_id']==tid and st['stop_id']==sid)]
    for seq_off, (sid, mins) in enumerate(mundak_offsets, start=90):
        data['stop_times'].append({
            'trip_id': tid, 'stop_id': sid,
            'arrival_time': hhmm(add(pala_t, mins)),
            'departure_time': hhmm(add(pala_t, mins)),
            'time_confidence': 'estimated', 'sequence': seq_off,
        })
    print(f'  {tid}: Pala={hhmm(pala_t)} Mundakkayam={hhmm(add(pala_t,110))}')

# ═══════════════════════════════════════════════════════════════════════════════
# 11. KUMILY / THEKKADY buses: apply full trip_029 gap pattern
#    Paika+30, Ponkunnam+60, Kanjirappally+80, Mundakkayam+110,
#    Peruvanthanam+120, Kuttikkanam+140, Peermedu+155, Vandiperiyar+180, Kumily+215
#    Thekkady = same time as Kumily
# ═══════════════════════════════════════════════════════════════════════════════
print('--- Kumily/Thekkady buses ---')
ensure_stop('stop_thekkady')
ensure_stop('stop_kumily')

kumily_offsets = [
    ('stop_paika',          30),
    ('stop_ponkunnam',      60),
    ('stop_kanjirappally',  80),
    ('stop_mundakkayam',   110),
    ('stop_peruvanthanam', 120),
    ('stop_kuttikkanam',   140),
    ('stop_peermedu',      155),
    ('stop_vandiperiyar',  180),
    ('stop_kumily',        215),
]

kumily_trips = [t for t in data['trips']
                if any(kw in (t.get('note') or '').lower()
                       for kw in ['kumily','thekkady'])
                and t['id'] != 'trip_029']  # already done

for t in kumily_trips:
    tid = t['id']
    pala_t = get_pala_time(tid)
    if not pala_t:
        print(f'  {tid}: no Pala time, skip')
        continue
    stops_to_add = list(kumily_offsets)
    # If note says thekkady, add Thekkady = same as Kumily time
    if 'thekkady' in (t.get('note') or '').lower():
        stops_to_add.append(('stop_thekkady', 215))
    for sid, _ in stops_to_add:
        data['stop_times'] = [st for st in data['stop_times']
                              if not (st['trip_id']==tid and st['stop_id']==sid)]
    for seq_off, (sid, mins) in enumerate(stops_to_add, start=90):
        data['stop_times'].append({
            'trip_id': tid, 'stop_id': sid,
            'arrival_time': hhmm(add(pala_t, mins)),
            'departure_time': hhmm(add(pala_t, mins)),
            'time_confidence': 'estimated', 'sequence': seq_off,
        })
    print(f'  {tid}: Pala={hhmm(pala_t)} Kumily={hhmm(add(pala_t,215))}')

# ── Save ─────────────────────────────────────────────────────────────────────
data['trips'] = list(trip_map.values())

with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('\n=== Done ===')
print('Stops:', len(data['stops']))
print('Trips:', len(data['trips']))
print('Stop-times:', len(data['stop_times']))
