"""
update_missed_extensions.py
===========================
Applies destination extensions to trips that were skipped earlier
because Pala time wasn't available yet (route_2 trips).

Specifically fixes trip_100, trip_101, and does a full sweep of ALL
trips with these note keywords to catch any remaining gaps.

Patterns (from Pala):
  Mundakkayam: Paika+30, Ponkunnam+60, Kanjirappally+80, Mundakkayam+110
  Kumily/Thekkady: + Peruvanthanam+120, Kuttikkanam+140, Peermedu+155, Vandiperiyar+180, Kumily+215
  Ranni: Ponkunnam+20, Kanjirappally+30, Erumely+55, Ranny+75 (Erumely+20)
  Erattupetta: Erattupetta+20 (only note buses, not Vagamon direction)
  Kottayam: LS/pvt Ettumanoor+30, Kottayam+60 | FP/SFP Ettumanoor+25, Kottayam+45
  Vagamon: Bharananganam+10, Erattupetta+30, Vagamon+90, Elappara+115, Kattapana+195
  Ponkunnam (via Paika): Paika+30, Ponkunnam+60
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

def get_pala(trip_id):
    for st in data['stop_times']:
        if st['trip_id'] == trip_id and st['stop_id'] == 'stop_pala':
            return parse(st.get('departure_time'))
    return None

def get_erumely(trip_id):
    for st in data['stop_times']:
        if st['trip_id'] == trip_id and st['stop_id'] in ('stop_erumely','stop_erumeli'):
            return parse(st.get('departure_time'))
    return None

def has_stop(trip_id, stop_id):
    return any(st['trip_id'] == trip_id and st['stop_id'] == stop_id
               and st.get('departure_time')
               for st in data['stop_times'])

def upsert(trip_id, stop_id, time_str, conf='estimated', seq=None):
    data['stop_times'] = [st for st in data['stop_times']
                          if not (st['trip_id'] == trip_id and st['stop_id'] == stop_id)]
    if seq is None:
        existing = [st for st in data['stop_times'] if st['trip_id'] == trip_id]
        seq = max((st.get('sequence',0) or 0 for st in existing), default=0) + 1
    data['stop_times'].append({
        'trip_id': trip_id, 'stop_id': stop_id,
        'arrival_time': time_str, 'departure_time': time_str,
        'time_confidence': conf, 'sequence': seq,
    })

# ── Mundakkayam pattern ─────────────────────────────────────────────────────
MUNDAK_STOPS = [
    ('stop_paika',         30, 90),
    ('stop_ponkunnam',     60, 91),
    ('stop_kanjirappally', 80, 92),
    ('stop_mundakkayam',  110, 93),
]

# ── Kumily pattern (extends Mundakkayam) ────────────────────────────────────
KUMILY_STOPS = MUNDAK_STOPS + [
    ('stop_peruvanthanam', 120, 94),
    ('stop_kuttikkanam',   140, 95),
    ('stop_peermedu',      155, 96),
    ('stop_vandiperiyar',  180, 97),
    ('stop_kumily',        215, 98),
]

def apply_pattern(tid, pattern, pala_t, label=''):
    applied = []
    for sid, offset, seq in pattern:
        t_val = hhmm(add(pala_t, offset))
        upsert(tid, sid, t_val, 'estimated', seq=seq)
        applied.append(f'{sid}={t_val}')
    print(f'  {tid} {label}: ' + ', '.join(applied[:3]) + ('...' if len(applied)>3 else ''))

# ════════════════════════════════════════════════════════════════════════════
# Full sweep: apply extensions to ALL applicable trips (catch any missed)
# ════════════════════════════════════════════════════════════════════════════

# 1. Mundakkayam (excluding Kumily buses - those get the full pattern)
print('=== Mundakkayam buses ===')
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if 'mundak' not in note and 'kanjirapally-mundakkayam' not in note:
        continue
    if any(kw in note for kw in ['kumily','thekkady']):
        continue  # handled below
    pala_t = get_pala(t['id'])
    if not pala_t:
        print(f"  {t['id']}: no Pala time, skip")
        continue
    apply_pattern(t['id'], MUNDAK_STOPS, pala_t, f"(note={t.get('note','')})")

# 2. Kumily / Thekkady (full chain + Thekkady = Kumily time)
print('\n=== Kumily/Thekkady buses ===')
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if not any(kw in note for kw in ['kumily','thekkady']):
        continue
    pala_t = get_pala(t['id'])
    if not pala_t:
        print(f"  {t['id']}: no Pala time, skip")
        continue
    apply_pattern(t['id'], KUMILY_STOPS, pala_t, f"(note={t.get('note','')})")
    if 'thekkady' in note:
        kumily_t = hhmm(add(pala_t, 215))
        upsert(t['id'], 'stop_thekkady', kumily_t, 'estimated', seq=99)
        print(f"    + Thekkady={kumily_t}")

# 3. Ranni/Erumely buses: Ponkunnam+20, Kanjirappally+30, Erumely+55, Ranny+75
print('\n=== Ranni buses (till Ranny) ===')
RANNI_KWS = ['ranni','erumely, ranni','erumely/ranni']
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if not any(kw in note for kw in RANNI_KWS):
        continue
    if t['id'] in ('trip_003','trip_004'):
        continue
    pala_t = get_pala(t['id'])
    if not pala_t:
        print(f"  {t['id']}: no Pala time, skip")
        continue
    for sid, offset, seq in [
        ('stop_ponkunnam',     20, 90),
        ('stop_kanjirappally', 30, 91),
        ('stop_erumely',       55, 92),
        ('stop_ranny',         75, 93),   # Erumely+20 = Pala+75
    ]:
        upsert(t['id'], sid, hhmm(add(pala_t, offset)), 'estimated', seq=seq)
    e_t = hhmm(add(pala_t, 55))
    r_t = hhmm(add(pala_t, 75))
    print(f"  {t['id']}: Erumely={e_t} Ranny={r_t}")

# 4. Ponkunnam-only buses via Paika
print('\n=== Ponkunnam-only buses ===')
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if 'ponkunnam' not in note:
        continue
    if any(kw in note for kw in ['erumely','erumeli','mundak','kumily']):
        continue
    pala_t = get_pala(t['id'])
    if not pala_t:
        print(f"  {t['id']}: no Pala time, skip")
        continue
    upsert(t['id'], 'stop_paika',    hhmm(add(pala_t, 30)), 'estimated', seq=90)
    upsert(t['id'], 'stop_ponkunnam',hhmm(add(pala_t, 60)), 'estimated', seq=91)
    print(f"  {t['id']}: Paika={hhmm(add(pala_t,30))} Ponkunnam={hhmm(add(pala_t,60))}")

# 5. Erattupetta-only buses (not Vagamon direction)
print('\n=== Erattupetta-only buses ===')
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if 'erattupetta' not in note:
        continue
    if any(kw in note for kw in ['vagamon','kattapana']):
        continue
    pala_t = get_pala(t['id'])
    if not pala_t:
        print(f"  {t['id']}: no Pala time, skip")
        continue
    upsert(t['id'], 'stop_erattupetta', hhmm(add(pala_t, 20)), 'estimated', seq=90)
    print(f"  {t['id']}: Erattupetta={hhmm(add(pala_t,20))}")

# 6. Vagamon/Kattapana buses
print('\n=== Vagamon/Kattapana buses ===')
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if not any(kw in note for kw in ['vagamon','kattapana']):
        continue
    pala_t = get_pala(t['id'])
    if not pala_t:
        print(f"  {t['id']}: no Pala time, skip")
        continue
    upsert(t['id'], 'stop_bharananganam', hhmm(add(pala_t,  10)), 'estimated', seq=90)
    upsert(t['id'], 'stop_erattupetta',   hhmm(add(pala_t,  30)), 'estimated', seq=91)
    upsert(t['id'], 'stop_vagamon',       hhmm(add(pala_t,  90)), 'estimated', seq=92)
    if 'kattapana' in note:
        upsert(t['id'], 'stop_elappara',  hhmm(add(pala_t, 115)), 'estimated', seq=93)
        upsert(t['id'], 'stop_kattapana', hhmm(add(pala_t, 195)), 'estimated', seq=94)
    print(f"  {t['id']}: Vagamon={hhmm(add(pala_t,90))}" +
          (f" Kattapana={hhmm(add(pala_t,195))}" if 'kattapana' in note else ''))

# 7. Kottayam buses
print('\n=== Kottayam buses ===')
for t in data['trips']:
    note = (t.get('note') or '').lower()
    if 'kottayam' not in note:
        continue
    if t['id'] in ('trip_010','trip_028'):
        continue
    pala_t = get_pala(t['id'])
    if not pala_t:
        print(f"  {t['id']}: no Pala time, skip")
        continue
    bc = (t.get('bus_class') or '').upper()
    is_fp = any(x in bc for x in ('FP','SFP','SF'))
    ettu_off  = 25 if is_fp else 30
    kotta_off = 45 if is_fp else 60
    upsert(t['id'], 'stop_ettumanoor', hhmm(add(pala_t, ettu_off)),  'estimated', seq=90)
    upsert(t['id'], 'stop_kottayam',   hhmm(add(pala_t, kotta_off)), 'estimated', seq=91)
    print(f"  {t['id']} ({t.get('operator')} {bc}): Ettumanoor={hhmm(add(pala_t,ettu_off))} Kottayam={hhmm(add(pala_t,kotta_off))}")

# ── Save ─────────────────────────────────────────────────────────────────────
with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('\n=== Done ===')
print('Stop-times:', len(data['stop_times']))
