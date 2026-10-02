"""
update_trips3.py
=================
Applies all user-specified updates from Sept 26 message:

1. trip_127: IIIT gate → Valavoor → Pala (exact times given)
2. trip_138 + all route_2 Vytilla/Ernakulam/Kozhikode trips: fill stops from Valavoor outward
3. trip_150 + all Nechiphuzhoor→Vytilla-direction trips: fill from Nechiphuzhoor outward
4. trip_182: full stop sequence (Erumeli→Chandanakampara, long KSRTC)
5. trip_245: add Erumely + Thulapalli
6. trip_255: update Ranny offset to 20 min (user-observed gap Erumeli→Ranny=20min)
7. trip_269 + other Ponkunnam buses: add Paika→Ponkunnam pattern
8. Vagamon/Kattapana pattern: Pala→Bharananganam+10, Erattupetta+30, Vagamon+90, Elappara+115, Kattapana+195
9. Ranny offset correction: 20 min from Erumeli (was 30, now 20 based on user reference)
10. Fix operator "St" + class "Rocky's" → operator "St Rocky's", class=None

SEGMENT RULES (confirmed):
  Route_2 from Valavoor towards Vytilla/Ernakulam:
    Pala = Valavoor - 15
    Valavoor = observed
    Uzhavoor = Valavoor + 10
    Monippally = Valavoor + 20
    Elanji = Valavoor + 30
    Piravom = Valavoor + 60
    Vytilla = Valavoor + 75

  Route_1 Nechiphuzhoor observed → forward to Ernakulam (via Piravom):
    Pala = Nech + 15
    Ramapuram = Nech + 15 (KSRTC:10, but use 15 for LS/private)
    Koothattukulam = Nech + 35
    Piravom = Nech + 55
    Thrippunithura = Nech + 85 (but for Vyttila-only trips, Vytilla ≈ Nech+105)
    Ernakulam = Nech + 110

  Erumeli → Ranny: 20 min (user-observed)

  Ponkunnam via Paika: Pala → Paika+30 → Ponkunnam+60

  Vagamon/Kattapana from Pala:
    Bharananganam = Pala + 10
    Erattupetta = Pala + 30
    Vagamon = Pala + 90
    Elappara = Pala + 115
    Kattapana = Pala + 195

  trip_245 Thulapalli: Erumeli + 30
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
    for fmt in ('%H:%M','%I:%M %p','%H:%M:%S'):
        try: return datetime.strptime(s.strip(), fmt)
        except: pass
    return None
def add(dt, mins): return dt + timedelta(minutes=mins)

existing_stop_ids = {s['id'] for s in data['stops']}
def ensure_stop(sid, name=None):
    if sid not in existing_stop_ids:
        data['stops'].append({'id': sid, 'name': name or sid.replace('stop_','').replace('_',' ').title(), 'lat': None, 'lon': None})
        existing_stop_ids.add(sid)
        print(f'  [+] {sid}')

def clear_st(trip_id):
    data['stop_times'] = [st for st in data['stop_times'] if st['trip_id'] != trip_id]

def get_st(trip_id):
    return [st for st in data['stop_times'] if st['trip_id'] == trip_id]

def get_time(trip_id, stop_id):
    for st in data['stop_times']:
        if st['trip_id'] == trip_id and st['stop_id'] == stop_id:
            return parse(st.get('departure_time'))
    return None

def upsert(trip_id, stop_id, time_str, conf='estimated', seq=None):
    data['stop_times'] = [st for st in data['stop_times']
                          if not (st['trip_id'] == trip_id and st['stop_id'] == stop_id)]
    if seq is None:
        seq = max((st.get('sequence',0) or 0 for st in get_st(trip_id)), default=0) + 1
    if time_str:
        data['stop_times'].append({
            'trip_id': trip_id, 'stop_id': stop_id,
            'arrival_time': time_str, 'departure_time': time_str,
            'time_confidence': conf, 'sequence': seq,
        })

def set_full(trip_id, entries):
    """entries: list of (stop_id, time_str_or_None, confidence)"""
    clear_st(trip_id)
    for seq, (sid, t, conf) in enumerate(entries, start=1):
        ensure_stop(sid)
        data['stop_times'].append({
            'trip_id': trip_id, 'stop_id': sid,
            'arrival_time': t or '', 'departure_time': t or '',
            'time_confidence': conf if t else 'unknown', 'sequence': seq,
        })

# ════════════════════════════════════════════════════════════════════════════════
# 1. trip_127: IIIT gate 17:04 → Valavoor 17:10 → Pala 17:25
# ════════════════════════════════════════════════════════════════════════════════
print('--- trip_127 IIIT→Pala ---')
ensure_stop('stop_iiit_gate', 'IIIT Kottayam Gate')
set_full('trip_127', [
    ('stop_iiit_gate', '17:04', 'estimated'),
    ('stop_valavoor',  '17:10', 'observed'),
    ('stop_pala',      '17:25', 'estimated'),
])
trip_map['trip_127']['note'] = 'IIIT-Pala'
print('  Done')

# ════════════════════════════════════════════════════════════════════════════════
# 2. trip_138 + all route_2 Vytilla/Ernakulam-direction trips
#    Valavoor = observed, add stops outward towards Vytilla/Ernakulam
#    Offsets from Valavoor (cumulative):
#      Pala = -15, Uzhavoor = +10, Monippally = +20, Elanji = +30
#      Piravom = +60, Vytilla = +75, Ernakulam = +80 (approx 5 min past Vytilla)
# ════════════════════════════════════════════════════════════════════════════════
print('\n--- Route_2 Vytilla/Ernakulam direction trips ---')
ensure_stop('stop_monippally')
ensure_stop('stop_elanji')
ensure_stop('stop_piravom')
ensure_stop('stop_vytilla', 'Vytilla Hub')
ensure_stop('stop_ernakulam')

VYTILLA_NOTES = ['vytilla','vyttila','ernakulam','guruvayoor','kozhikode','thrissur','palakkad','kannur','high court']

# For Ernakulam-only, use +80; for Vytilla/Vyttila-only, stop at +75
# We'll add Ernakulam only if note mentions it explicitly
r2_trips = [t for t in data['trips']
            if t.get('route_id') == 'route_2'
            and any(kw in (t.get('note') or '').lower() for kw in VYTILLA_NOTES)]

updated_r2 = 0
for t in r2_trips:
    tid = t['id']
    val_t = get_time(tid, 'stop_valavoor')
    if not val_t:
        print(f'  {tid}: no Valavoor time, skip')
        continue
    note_l = (t.get('note') or '').lower()
    # Always add Pala (before Valavoor in this direction)
    upsert(tid, 'stop_pala',       hhmm(add(val_t, -15)), 'estimated', seq=0)
    # Add stops going outward from Valavoor towards Vytilla
    upsert(tid, 'stop_uzhavoor',   hhmm(add(val_t,  10)), 'estimated', seq=50)
    upsert(tid, 'stop_monippally', hhmm(add(val_t,  20)), 'estimated', seq=51)
    upsert(tid, 'stop_elanji',     hhmm(add(val_t,  30)), 'estimated', seq=52)
    upsert(tid, 'stop_piravom',    hhmm(add(val_t,  60)), 'estimated', seq=53)
    upsert(tid, 'stop_vytilla',    hhmm(add(val_t,  75)), 'estimated', seq=54)
    if any(kw in note_l for kw in ['ernakulam','guruvayoor','kozhikode','thrissur','palakkad','kannur']):
        upsert(tid, 'stop_ernakulam', hhmm(add(val_t, 80)), 'estimated', seq=55)
    updated_r2 += 1

print(f'  Updated {updated_r2} route_2 Vytilla-direction trips')

# ════════════════════════════════════════════════════════════════════════════════
# 3. Nechiphuzhoor → Vytilla-direction trips (route_1 trips going past Pala to Vytilla/Ernakulam)
#    trip_150 and similar: note=Vyttila/Ernakulam, observed=Nechiphuzhoor
#    Offsets from Nechiphuzhoor (forward past Pala then towards Ernakulam):
#      Pala = +15, Ramapuram_back = -15, Koothattukulam_back = -35
#      Piravom = -55, Thrippunithura = -85, Vytilla = -105, Ernakulam = -110
#    Since bus goes from Nech towards Vytilla (passing through Koothattukulam then Piravom etc):
#      Actually for Vyttila buses going AWAY from Pala:
#      Nechiphuzhoor → Ramapuram (+10 KSRTC/+15 pvt) → Koothattukulam (+35) →
#      Piravom (+55) → Thrippunithura (+85) → Vytilla (+105)
# ════════════════════════════════════════════════════════════════════════════════
print('\n--- Nechiphuzhoor→Vytilla direction trips (route_1) ---')
VYTILLA_KWS = ['vytilla','vyttila','ernakulam','guruvayoor','kozhikode','thrissur']

vyttila_r1_trips = [t for t in data['trips']
                    if t.get('route_id') == 'route_1'
                    and any(kw in (t.get('note') or '').lower() for kw in VYTILLA_KWS)]

updated_v = 0
for t in vyttila_r1_trips:
    tid = t['id']
    nech_t = get_time(tid, 'stop_nechiphuzhoor')
    if not nech_t:
        print(f'  {tid}: no Nechiphuzhoor time, skip')
        continue
    note_l = (t.get('note') or '').lower()
    is_ksrtc = (t.get('operator') or '').upper().startswith('KSRTC')
    ramp_off = 10 if is_ksrtc else 15

    # Add Pala (for buses passing through Pala going Ernakulam direction, include Pala)
    upsert(tid, 'stop_pala',           hhmm(add(nech_t, -15)),        'estimated', seq=0)
    # Add stops from Nechiphuzhoor going towards Koothattukulam/Ernakulam
    upsert(tid, 'stop_ramapuram',      hhmm(add(nech_t, ramp_off)),   'estimated', seq=50)
    upsert(tid, 'stop_koothattukulam', hhmm(add(nech_t, ramp_off+25)),'estimated', seq=51)
    upsert(tid, 'stop_piravom',        hhmm(add(nech_t, ramp_off+45)),'estimated', seq=52)
    upsert(tid, 'stop_thrippunithura', hhmm(add(nech_t, ramp_off+75)),'estimated', seq=53)
    upsert(tid, 'stop_vytilla',        hhmm(add(nech_t, ramp_off+95)),'estimated', seq=54)
    if any(kw in note_l for kw in ['ernakulam','guruvayoor','kozhikode','thrissur','palakkad','kannur']):
        upsert(tid, 'stop_ernakulam',  hhmm(add(nech_t, ramp_off+100)),'estimated', seq=55)
    updated_v += 1

print(f'  Updated {updated_v} route_1 Vytilla-direction trips')

# ════════════════════════════════════════════════════════════════════════════════
# 4. trip_182: Erumeli→Chandanakampara KSRTC (Nechiphuzhoor 18:40 observed)
# ════════════════════════════════════════════════════════════════════════════════
print('\n--- trip_182 Erumeli→Chandanakampara ---')
nech_182 = parse('18:40')
pala_182 = add(nech_182, -15)  # 18:25

new_stops_182 = [
    # Southbound stops (before Pala) - add stops without times per user rule
    ('stop_erumely',          None,    'unknown'),
    ('stop_kanjirappally',    None,    'unknown'),
    ('stop_erattupetta',      None,    'unknown'),
    ('stop_bharananganam',    None,    'unknown'),
    ('stop_pala',             hhmm(pala_182), 'estimated'),
    # Northbound: Pala→Nechiphuzhoor→Koothattukulam→Piravom→Ernakulam
    ('stop_nechiphuzhoor',     '18:40', 'observed'),
    ('stop_ramapuram',        hhmm(add(nech_182, 10)),  'estimated'),
    ('stop_koothattukulam',   hhmm(add(nech_182, 35)),  'estimated'),
    ('stop_piravom',          hhmm(add(nech_182, 55)),  'estimated'),
    ('stop_thrippunithura',   hhmm(add(nech_182, 85)),  'estimated'),
    # From Ernakulam: user-provided observed times
    ('stop_ernakulam',        '20:40', 'observed'),
    ('stop_aluva',            '21:20', 'observed'),
    ('stop_angamaly',         '21:45', 'observed'),
    ('stop_chalakudy',        '22:10', 'observed'),
    ('stop_puthukkad',        '22:40', 'observed'),
    ('stop_thrissur',         '23:00', 'observed'),
    ('stop_kunnamkulam',      '23:45', 'observed'),
    ('stop_changaramkulam',   '00:05', 'observed'),
    ('stop_edappal',          '00:20', 'observed'),
    ('stop_kuttipuram',       '00:35', 'observed'),
    ('stop_valanchery',       '00:45', 'observed'),
    ('stop_kottakkal',        '01:05', 'observed'),
    ('stop_kozhikode_university', '01:40', 'observed'),
    ('stop_kozhikode',        '02:10', 'observed'),
    ('stop_koyilandy',        '03:00', 'observed'),
    ('stop_vadakara',         '03:40', 'observed'),
    ('stop_thalassery',       '04:20', 'observed'),
    ('stop_kuthuparamba',     '04:40', 'observed'),
    ('stop_mattannur',        '05:00', 'observed'),
    ('stop_iritty',           '05:20', 'observed'),
    ('stop_payyavoor',        '05:55', 'observed'),
    ('stop_chandanakampara',  '06:15', 'observed'),
]

# Ensure all new stops
for sid, _, _ in new_stops_182:
    ensure_stop(sid)

set_full('trip_182', new_stops_182)
trip_map['trip_182']['direction'] = 'erumely_to_chandanakampara'
print(f'  Done: {len(new_stops_182)} stops set')

# ════════════════════════════════════════════════════════════════════════════════
# 5. trip_245: Add Erumely + Thulapalli (Nechiphuzhoor 15:45 observed)
#    Pala = 16:00, Ponkunnam = 16:20, Kanjirappally = 16:30, Erumely = 16:55
#    Thulapalli = Erumely + 30 = 17:25
# ════════════════════════════════════════════════════════════════════════════════
print('\n--- trip_245 Erumely + Thulapalli ---')
ensure_stop('stop_thulapalli')
pala_245 = get_time('trip_245', 'stop_pala')  # 16:00
if pala_245:
    erumely_t = add(pala_245, 55)  # 16:55
    thulapalli_t = add(erumely_t, 30)  # 17:25
    for sid, mins in [('stop_ponkunnam',20),('stop_kanjirappally',30),('stop_erumely',55)]:
        upsert('trip_245', sid, hhmm(add(pala_245, mins)), 'estimated', seq=90+(mins//10))
    upsert('trip_245', 'stop_thulapalli', hhmm(thulapalli_t), 'estimated', seq=100)
    print(f'  Erumely={hhmm(erumely_t)} Thulapalli={hhmm(thulapalli_t)}')

# ════════════════════════════════════════════════════════════════════════════════
# 6. Ranny offset correction: 20 min from Erumeli (user-observed)
#    Update all trips that had Ranny calculated with old 30-min gap
#    Now: Erumeli → Ranny = 20 min
# ════════════════════════════════════════════════════════════════════════════════
print('\n--- Ranny offset correction (20 min from Erumeli) ---')
ensure_stop('stop_ranny', 'Ranny')

ranni_trips = [t for t in data['trips']
               if any(kw in (t.get('note') or '').lower()
                      for kw in ['ranni','erumely, ranni','erumely/ranni'])]
for t in ranni_trips:
    tid = t['id']
    if tid in ('trip_003','trip_004'): continue  # those have user-explicit times
    erumely_t = get_time(tid, 'stop_erumely')
    if not erumely_t: continue
    ranny_t = add(erumely_t, 20)
    upsert(tid, 'stop_ranny', hhmm(ranny_t), 'estimated', seq=95)
    print(f'  {tid}: Erumely={hhmm(erumely_t)} Ranny={hhmm(ranny_t)}')

# ════════════════════════════════════════════════════════════════════════════════
# 7. trip_269 + other Ponkunnam buses: Paika+30, Ponkunnam+60 from Pala
# ════════════════════════════════════════════════════════════════════════════════
print('\n--- Ponkunnam buses via Paika (+30/+60 from Pala) ---')
ensure_stop('stop_paika', 'Paika')
ensure_stop('stop_ponkunnam', 'Ponkunnam')

PONKUNNAM_TRIPS = ['trip_091','trip_092','trip_268','trip_269']
for tid in PONKUNNAM_TRIPS:
    if tid not in trip_map: continue
    pala_t = get_time(tid, 'stop_pala')
    if not pala_t:
        print(f'  {tid}: no Pala time'); continue
    upsert(tid, 'stop_paika',    hhmm(add(pala_t, 30)), 'estimated', seq=90)
    upsert(tid, 'stop_ponkunnam',hhmm(add(pala_t, 60)), 'estimated', seq=91)
    print(f'  {tid}: Pala={hhmm(pala_t)} Paika={hhmm(add(pala_t,30))} Ponkunnam={hhmm(add(pala_t,60))}')

# ════════════════════════════════════════════════════════════════════════════════
# 8. Vagamon/Kattapana pattern for all vagamon/kattapana trips
#    Pala→Bharananganam+10, Erattupetta+30, Vagamon+90, Elappara+115, Kattapana+195
# ════════════════════════════════════════════════════════════════════════════════
print('\n--- Vagamon/Kattapana buses ---')
ensure_stop('stop_bharananganam', 'Bharananganam')
ensure_stop('stop_vagamon', 'Vagamon')
ensure_stop('stop_elappara', 'Elappara')
ensure_stop('stop_kattapana', 'Kattapana')

vagamon_trips = [t for t in data['trips']
                 if any(kw in (t.get('note') or '').lower()
                        for kw in ['vagamon','kattapana'])]
for t in vagamon_trips:
    tid = t['id']
    pala_t = get_time(tid, 'stop_pala')
    if not pala_t:
        print(f'  {tid}: no Pala time, skip'); continue
    upsert(tid, 'stop_bharananganam', hhmm(add(pala_t, 10)),  'estimated', seq=90)
    upsert(tid, 'stop_erattupetta',   hhmm(add(pala_t, 30)),  'estimated', seq=91)
    upsert(tid, 'stop_vagamon',       hhmm(add(pala_t, 90)),  'estimated', seq=92)
    note_l = (t.get('note') or '').lower()
    if 'kattapana' in note_l:
        upsert(tid, 'stop_elappara',  hhmm(add(pala_t, 115)), 'estimated', seq=93)
        upsert(tid, 'stop_kattapana', hhmm(add(pala_t, 195)), 'estimated', seq=94)
    print(f'  {tid}: Vagamon={hhmm(add(pala_t,90))}' + (f' Kattapana={hhmm(add(pala_t,195))}' if 'kattapana' in note_l else ''))

# ════════════════════════════════════════════════════════════════════════════════
# 9. Fix "St" operator split (Rocky's is operator, not class)
#    operator="St" + bus_class="Rocky's" → operator="St Rocky's", bus_class=None
# ════════════════════════════════════════════════════════════════════════════════
print('\n--- Fix St Rocky\'s operator ---')
fixed = 0
for t in data['trips']:
    op = (t.get('operator') or '').strip()
    bc = (t.get('bus_class') or '').strip()
    if op.lower() in ('st', 'st.') and bc.lower() in ("rocky's", 'rocky\'s', 'thomas', 'george', 'mary'):
        t['operator'] = op + ' ' + bc
        t['bus_class'] = None
        fixed += 1
    # Also fix plain "St" operator where note has Rocky info
    if op == 'St' and not bc:
        pass  # leave as-is if no class to merge

print(f'  Fixed {fixed} trips')

# ════════════════════════════════════════════════════════════════════════════════
# Save
# ════════════════════════════════════════════════════════════════════════════════
data['trips'] = list(trip_map.values())

with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('\n=== Done ===')
print('Stops:', len(data['stops']))
print('Trips:', len(data['trips']))
print('Stop-times:', len(data['stop_times']))
