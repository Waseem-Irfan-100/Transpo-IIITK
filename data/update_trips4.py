"""
update_trips4.py
================
1. trip_138: Set full observed route (KSRTC Ernakulam/Guruvayoor/Kozhikode)
   Valavoor observed, all KSRTC-provided stops observed, intermediates estimated

2. Update ALL route_2 Vytilla-direction trips with corrected offsets from Valavoor:
   Pala = Valavoor - 15
   Uzhavoor = +10, Monippally = +20, Elanji = +30, Piravom = +50 (was +60)
   Thrippunithura = +80, Vytilla = +100, Ernakulam = +105
   High Court = Vytilla + 10

3. Guruvayoor/Kozhikode buses (via Varapuzha route) - offsets from Vytilla:
   Varapuzha +20, Paravoor North +45, Kodungallur +65, Triprayar +120,
   Guruvayoor +170, Ponnani +230, Tirur +260, Tanur +280,
   Parappanangadi +295, Kozhikode University +315, Kozhikode +360

4. trip_182: Fix southbound stops (Erumeli→Pala) with corrected Erattupetta gaps:
   Pala - 15 = Bharananganam
   Pala - 25 = Erattupetta
   Pala - 70 = Kanjirappally (Erattupetta + 45)

5. trip_139 and similar: Add Pala = Valavoor - 15 (Ponkunnam also if available from trip_138)

6. Update Vagamon buses with corrected Bharananganam/Erattupetta gaps:
   Bharananganam = Pala + 15 (was +10), Erattupetta = Pala + 25 (was +30)
   Vagamon = Pala + 90 (Erattupetta + 65)

OBSERVED STOPS (never estimated): Nechiphuzhoor, Valavoor
All others = estimated (unless explicitly from KSRTC app data = observed)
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
    for fmt in ('%H:%M','%I:%M %p','%I:%M%p'):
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

def clear_st(tid):
    data['stop_times'] = [st for st in data['stop_times'] if st['trip_id'] != tid]

def get_sts(tid):
    return [st for st in data['stop_times'] if st['trip_id'] == tid]

def get_time(tid, sid):
    for st in data['stop_times']:
        if st['trip_id'] == tid and st['stop_id'] == sid:
            return parse(st.get('departure_time'))
    return None

def upsert(tid, sid, time_str, conf='estimated', seq=None):
    data['stop_times'] = [st for st in data['stop_times']
                          if not (st['trip_id'] == tid and st['stop_id'] == sid)]
    if seq is None:
        seq = max((st.get('sequence',0) or 0 for st in get_sts(tid)), default=0) + 1
    data['stop_times'].append({
        'trip_id': tid, 'stop_id': sid,
        'arrival_time': time_str, 'departure_time': time_str,
        'time_confidence': conf, 'sequence': seq,
    })

def set_full(tid, entries):
    clear_st(tid)
    for seq, (sid, t, conf) in enumerate(entries, start=1):
        ensure_stop(sid)
        data['stop_times'].append({
            'trip_id': tid, 'stop_id': sid,
            'arrival_time': t or '', 'departure_time': t or '',
            'time_confidence': conf if t else 'unknown', 'sequence': seq,
        })

# ── Ensure all new stops ──────────────────────────────────────────────────────
for sid, name in [
    ('stop_varapuzha',       'Varapuzha'),
    ('stop_paravoor_north',  'Paravoor North'),
    ('stop_kodungallur',     'Kodungallur'),
    ('stop_triprayar',       'Triprayar'),
    ('stop_guruvayoor',      'Guruvayoor'),
    ('stop_ponnani',         'Ponnani'),
    ('stop_tirur',           'Tirur'),
    ('stop_tanur',           'Tanur'),
    ('stop_parappanangadi',  'Parappanangadi'),
    ('stop_thrippunithura',  'Thrippunithura'),
    ('stop_ponkunnam',       'Ponkunnam'),
]:
    ensure_stop(sid, name)

# ════════════════════════════════════════════════════════════════════════════
# 1. trip_138 full observed route
#    Valavoor 05:25 (observed), Ponkunnam 04:50 (given), Pala 05:10 (given)
#    Uzhavoor/Monippally/Elanji = estimated from Valavoor
#    Piravom onwards = observed (KSRTC data)
# ════════════════════════════════════════════════════════════════════════════
print('--- trip_138 Full Route (Guruvayoor/Kozhikode) ---')
val_t = parse('05:25')
set_full('trip_138', [
    ('stop_ponkunnam',           '04:50', 'observed'),
    ('stop_pala',                '05:10', 'observed'),
    ('stop_valavoor',            '05:25', 'observed'),
    ('stop_uzhavoor',            hhmm(add(val_t, 10)),  'estimated'),
    ('stop_monippally',          hhmm(add(val_t, 20)),  'estimated'),
    ('stop_elanji',              hhmm(add(val_t, 30)),  'estimated'),
    ('stop_piravom',             '06:30', 'observed'),
    ('stop_thrippunithura',      '07:10', 'observed'),
    ('stop_vytilla',             '07:20', 'observed'),
    ('stop_varapuzha',           '07:40', 'observed'),
    ('stop_paravoor_north',      '08:05', 'observed'),
    ('stop_kodungallur',         '08:25', 'observed'),
    ('stop_triprayar',           '09:20', 'observed'),
    ('stop_guruvayoor',          '10:10', 'observed'),
    ('stop_ponnani',             '11:10', 'observed'),
    ('stop_tirur',               '11:40', 'observed'),
    ('stop_tanur',               '12:00', 'observed'),
    ('stop_parappanangadi',      '12:15', 'observed'),
    ('stop_kozhikode_university','12:35', 'observed'),
    ('stop_kozhikode',           '13:20', 'observed'),
])
print('  Done: 20 stops')

# ════════════════════════════════════════════════════════════════════════════
# 2. ALL route_2 Vytilla-direction trips: re-apply corrected offsets
#    Corrected: Piravom=+50 (was +60), Thrippunithura=+80 (new),
#               Vytilla=+100 (was +75), Ernakulam=+105 (was +80)
# ════════════════════════════════════════════════════════════════════════════
print('\n--- Re-applying corrected Valavoor→Vytilla offsets ---')
VYTILLA_KWS = ['vytilla','vyttila','ernakulam','guruvayoor','kozhikode','thrissur','palakkad','kannur','high court']

r2_vyt_trips = [t for t in data['trips']
                if t.get('route_id') == 'route_2'
                and any(kw in (t.get('note') or '').lower() for kw in VYTILLA_KWS)
                and t['id'] != 'trip_138']  # already done above

for t in r2_vyt_trips:
    tid = t['id']
    val_t = get_time(tid, 'stop_valavoor')
    if not val_t: print(f'  {tid}: no Valavoor time, skip'); continue
    note_l = (t.get('note') or '').lower()

    # Core stops to/from Vytilla
    upsert(tid, 'stop_pala',            hhmm(add(val_t, -15)), 'estimated', seq=0)
    upsert(tid, 'stop_uzhavoor',        hhmm(add(val_t,  10)), 'estimated', seq=50)
    upsert(tid, 'stop_monippally',      hhmm(add(val_t,  20)), 'estimated', seq=51)
    upsert(tid, 'stop_elanji',          hhmm(add(val_t,  30)), 'estimated', seq=52)
    upsert(tid, 'stop_piravom',         hhmm(add(val_t,  50)), 'estimated', seq=53)
    upsert(tid, 'stop_thrippunithura',  hhmm(add(val_t,  80)), 'estimated', seq=54)
    upsert(tid, 'stop_vytilla',         hhmm(add(val_t, 100)), 'estimated', seq=55)

    if 'high court' in note_l:
        upsert(tid, 'stop_high_court',  hhmm(add(val_t, 110)), 'estimated', seq=56)

    if any(kw in note_l for kw in ['ernakulam','thrissur','palakkad','kannur']):
        upsert(tid, 'stop_ernakulam',   hhmm(add(val_t, 105)), 'estimated', seq=57)

    # Guruvayoor/Kozhikode: continue from Vytilla via Varapuzha route
    if 'guruvayoor' in note_l or 'kozhikode' in note_l or 'kannur' in note_l:
        vyt_t = add(val_t, 100)  # Vytilla time
        upsert(tid, 'stop_varapuzha',          hhmm(add(vyt_t,  20)), 'estimated', seq=60)
        upsert(tid, 'stop_paravoor_north',     hhmm(add(vyt_t,  45)), 'estimated', seq=61)
        upsert(tid, 'stop_kodungallur',        hhmm(add(vyt_t,  65)), 'estimated', seq=62)
        upsert(tid, 'stop_triprayar',          hhmm(add(vyt_t, 120)), 'estimated', seq=63)
        upsert(tid, 'stop_guruvayoor',         hhmm(add(vyt_t, 170)), 'estimated', seq=64)
        if any(kw in note_l for kw in ['kozhikode','kannur']):
            upsert(tid, 'stop_ponnani',            hhmm(add(vyt_t, 230)), 'estimated', seq=65)
            upsert(tid, 'stop_tirur',              hhmm(add(vyt_t, 260)), 'estimated', seq=66)
            upsert(tid, 'stop_tanur',              hhmm(add(vyt_t, 280)), 'estimated', seq=67)
            upsert(tid, 'stop_parappanangadi',     hhmm(add(vyt_t, 295)), 'estimated', seq=68)
            upsert(tid, 'stop_kozhikode_university',hhmm(add(vyt_t,315)), 'estimated', seq=69)
            upsert(tid, 'stop_kozhikode',          hhmm(add(vyt_t, 360)), 'estimated', seq=70)

    print(f'  {tid}: Valavoor={hhmm(val_t)} Vytilla={hhmm(add(val_t,100))}' +
          (f' Guruvayoor={hhmm(add(val_t,270))}' if 'guruvayoor' in note_l else ''))

# ════════════════════════════════════════════════════════════════════════════
# 3. trip_182: Fix southbound stops before Pala using corrected gaps
#    Image: Pala→Bharananganam=+15, Bharananganam→Erattupetta=+10, Erattupetta→Kanjirappally=+45
#    In reverse (Erumeli→Pala direction):
#    Kanjirappally = Pala - 70, Erattupetta = Pala - 25, Bharananganam = Pala - 15
# ════════════════════════════════════════════════════════════════════════════
print('\n--- trip_182 southbound stops (corrected Erattupetta gaps) ---')
nech_182 = parse('18:40')
pala_182 = add(nech_182, -15)  # 18:25

# Remove old southbound stops and reset with corrected times
for sid in ['stop_erumely','stop_kanjirappally','stop_erattupetta','stop_bharananganam','stop_pala']:
    data['stop_times'] = [st for st in data['stop_times']
                          if not (st['trip_id'] == 'trip_182' and st['stop_id'] == sid)]

southbound_182 = [
    ('stop_erumely',         None,            'unknown'),   # not defined per user rule
    ('stop_kanjirappally',   hhmm(add(pala_182, -70)), 'estimated'),  # 17:15
    ('stop_erattupetta',     hhmm(add(pala_182, -25)), 'estimated'),  # 18:00
    ('stop_bharananganam',   hhmm(add(pala_182, -15)), 'estimated'),  # 18:10
    ('stop_pala',            hhmm(pala_182),  'estimated'),            # 18:25
]
for seq, (sid, t, conf) in enumerate(southbound_182, start=1):
    ensure_stop(sid)
    data['stop_times'].append({
        'trip_id': 'trip_182', 'stop_id': sid,
        'arrival_time': t or '', 'departure_time': t or '',
        'time_confidence': conf if t else 'unknown', 'sequence': seq,
    })
print(f'  Kanjirappally=17:15, Erattupetta=18:00, Bharananganam=18:10, Pala=18:25')

# ════════════════════════════════════════════════════════════════════════════
# 4. Update Vagamon buses with corrected gaps:
#    Bharananganam = Pala + 15, Erattupetta = Pala + 25, Vagamon = Pala + 90
#    (Erattupetta → Vagamon = 65 min)
# ════════════════════════════════════════════════════════════════════════════
print('\n--- Vagamon buses (corrected Bharananganam/Erattupetta gaps) ---')
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if not any(kw in note for kw in ['vagamon','kattapana']):
        continue
    pala_t = get_time(t['id'], 'stop_pala')
    if not pala_t: print(f"  {t['id']}: no Pala time"); continue
    upsert(t['id'], 'stop_bharananganam', hhmm(add(pala_t,  15)), 'estimated', seq=90)
    upsert(t['id'], 'stop_erattupetta',   hhmm(add(pala_t,  25)), 'estimated', seq=91)
    upsert(t['id'], 'stop_vagamon',       hhmm(add(pala_t,  90)), 'estimated', seq=92)
    if 'kattapana' in note:
        upsert(t['id'], 'stop_elappara',  hhmm(add(pala_t, 115)), 'estimated', seq=93)
        upsert(t['id'], 'stop_kattapana', hhmm(add(pala_t, 195)), 'estimated', seq=94)
    print(f"  {t['id']}: Bhar={hhmm(add(pala_t,15))} Erattupetta={hhmm(add(pala_t,25))} Vagamon={hhmm(add(pala_t,90))}")

# ── Save ─────────────────────────────────────────────────────────────────────
with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('\n=== Done ===')
print('Stops:', len(data['stops']))
print('Stop-times:', len(data['stop_times']))
