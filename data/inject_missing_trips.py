"""
inject_missing_trips.py
=======================
Injects the missing Valavoor (Uzhavoor direction) and Nechiphuzhoor (Thrissur direction) PM trips,
calculates all offsets based on the provided logic, and appends them to gtfs_buses.json.
"""

import json
from datetime import datetime, timedelta

JSON_PATH = 'data/gtfs_buses.json'
with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

# Find highest trip ID to continue numbering
trip_ids = [int(t['id'].split('_')[1]) for t in data['trips'] if t['id'].startswith('trip_')]
next_trip_num = max(trip_ids) + 1 if trip_ids else 1

def hhmm(dt): return dt.strftime('%H:%M')
def parse(s):
    if not s: return None
    for fmt in ('%H:%M','%I:%M %p','%I:%M%p'):
        try: return datetime.strptime(s.strip().upper(), fmt)
        except: pass
    return None
def add(dt, mins): return dt + timedelta(minutes=mins)

def create_trip(route_id, op, note):
    global next_trip_num
    tid = f"trip_{next_trip_num:03d}"
    next_trip_num += 1
    
    # Determine bus class
    bclass = ""
    for c in ["LS", "FP", "SF", "SFP", "AC"]:
        if c in note:
            bclass = c
            note = note.replace(c, "").strip()
            break
            
    # Clean up note
    note = note.replace("()","").replace("( )","").strip()
    
    data['trips'].append({
        "id": tid,
        "route_id": route_id,
        "service_id": "service_1",
        "trip_headsign": note,
        "direction_id": 0,
        "shape_id": "shape_1",
        "operator": op,
        "bus_class": bclass,
        "note": note,
        "direction": route_id.replace('route_','')
    })
    return tid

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

print("Injecting missing Valavoor -> Uzhavoor direction PM trips...")

val_trips = [
    ("13:15", "Christuraj", "Koothattukulam"),
    ("13:35", "St Mary", "Piravom"),
    ("13:45", "St George", "Vyttila"),
    ("14:05", "Christuraj", "Koothattukulam"),
    ("14:10", "KSRTC", "FP (Thrissur)"),
    ("14:45", "Christuraj", "Koothattukulam"),
    ("15:15", "Christuraj", "Koothattukulam"),
    ("15:50", "Christuraj", "Piravom"),
    ("16:15", "Christin", "Vyttila"),
    ("16:25", "Christuraj", "Uzhavoor"),
    ("16:30", "Sivaparvathy", "Vaikom"),
    ("16:40", "KSRTC", "FP (Thrissur, Palakkad)"),
    ("16:45", "Christuraj", "Koothattukulam"),
    ("17:05", "KSRTC", "Koothattukulam"),
    ("17:20", "KSRTC", "LS (Ernakulam)"),
    ("17:25", "Christuraj", "Koothattukulam"),
    ("17:30", "Kuzhithottu", "Uzhavoor"),
    ("17:50", "Christuraj", "Koothattukulam"),
    ("18:10", "St Mary", "Piravom"),
    ("18:15", "KSRTC", "FP (Thrissur, Kozhikode, Kannur)"),
    ("18:45", "Christuraj", "Uzhavoor"),
    ("19:00", "Christuraj", "Uzhavoor"),
    ("19:20", "Christuraj", "Uzhavoor (Last Bus)")
]

for t_str, op, note in val_trips:
    tid = create_trip("route_2", op, note)
    val_t = parse(t_str)
    note_l = note.lower()
    
    upsert(tid, 'stop_pala', hhmm(add(val_t, -15)), 'estimated', 0)
    upsert(tid, 'stop_valavoor', hhmm(val_t), 'observed', 10)
    
    # Uzhavoor is default +10
    upsert(tid, 'stop_uzhavoor', hhmm(add(val_t, 10)), 'estimated', 20)
    
    if 'koothattukulam' in note_l:
        # Pala -> Valavoor -> Uzhavoor -> Koothattukulam
        upsert(tid, 'stop_koothattukulam', hhmm(add(val_t, 35)), 'estimated', 30) # +25 from Uzhavoor
        
    elif 'piravom' in note_l:
        # Pala -> Valavoor -> Uzhavoor -> Monippally -> Piravom
        upsert(tid, 'stop_monippally', hhmm(add(val_t, 20)), 'estimated', 30)
        upsert(tid, 'stop_piravom', hhmm(add(val_t, 50)), 'estimated', 40)
        
    elif any(k in note_l for k in ['vyttila', 'ernakulam', 'thrissur', 'kozhikode', 'palakkad']):
        # Standard route_2 Vyttila direction
        upsert(tid, 'stop_monippally', hhmm(add(val_t, 20)), 'estimated', 30)
        upsert(tid, 'stop_elanji', hhmm(add(val_t, 30)), 'estimated', 40)
        upsert(tid, 'stop_piravom', hhmm(add(val_t, 50)), 'estimated', 50)
        upsert(tid, 'stop_thrippunithura', hhmm(add(val_t, 80)), 'estimated', 60)
        upsert(tid, 'stop_vyttila', hhmm(add(val_t, 100)), 'estimated', 70)
        upsert(tid, 'stop_ernakulam', hhmm(add(val_t, 105)), 'estimated', 80)
        
        if 'thrissur' in note_l:
            upsert(tid, 'stop_varapuzha', hhmm(add(val_t, 125)), 'estimated', 90)
            upsert(tid, 'stop_paravoor_north', hhmm(add(val_t, 150)), 'estimated', 100)
            upsert(tid, 'stop_kodungallur', hhmm(add(val_t, 170)), 'estimated', 110)
            upsert(tid, 'stop_triprayar', hhmm(add(val_t, 225)), 'estimated', 120)
            upsert(tid, 'stop_thrissur', hhmm(add(val_t, 260)), 'estimated', 130) # Approx 2h35m from Ernakulam (from 6:10am bus)

        if 'palakkad' in note_l:
            # 1hr 30mins from Thrissur
            upsert(tid, 'stop_palakkad', hhmm(add(val_t, 260 + 90)), 'estimated', 140)

        if 'kozhikode' in note_l:
            # From Ernakulam/Vyttila to Kozhikode is usually +360 from Vyttila = +460 from Valavoor
            upsert(tid, 'stop_kozhikode', hhmm(add(val_t, 460)), 'estimated', 200)
            
            if 'kannur' in note_l:
                # Kozhikode + 2hr30mins (150 mins)
                upsert(tid, 'stop_kannur', hhmm(add(val_t, 460 + 150)), 'estimated', 210)

    elif 'vaikom' in note_l:
        # Default offset for Vaikom, let's say +60 from Valavoor via Uzhavoor
        upsert(tid, 'stop_vaikom', hhmm(add(val_t, 60)), 'estimated', 30)

print("\nInjecting missing Nechiphuzhoor -> Thrissur trips...")

nech_trips = [
    ("05:10", "KSRTC", "FP (Thrissur, Aanakkatti)"),
    ("05:50", "KSRTC", "FP (Thrissur, Kozhikode)"),
    ("07:20", "KSRTC", "SF (Thrissur, Kozhikode, Sultan Batheri)")
]

for t_str, op, note in nech_trips:
    tid = create_trip("route_3", op, note)
    nech_t = parse(t_str)
    note_l = note.lower()
    
    upsert(tid, 'stop_pala', hhmm(add(nech_t, -15)), 'estimated', 0)
    upsert(tid, 'stop_nechiphuzhoor', hhmm(nech_t), 'observed', 10)
    
    # Nechiphuzhoor -> Thrissur offsets
    upsert(tid, 'stop_ramapuram', hhmm(add(nech_t, 10)), 'estimated', 20)
    upsert(tid, 'stop_koothattukulam', hhmm(add(nech_t, 30)), 'estimated', 30)
    upsert(tid, 'stop_muvattupuzha', hhmm(add(nech_t, 50)), 'estimated', 40)
    upsert(tid, 'stop_perumbavoor', hhmm(add(nech_t, 75)), 'estimated', 50)
    upsert(tid, 'stop_angamaly', hhmm(add(nech_t, 105)), 'estimated', 60)
    upsert(tid, 'stop_chalakudy', hhmm(add(nech_t, 125)), 'estimated', 70)
    upsert(tid, 'stop_thrissur', hhmm(add(nech_t, 210)), 'estimated', 80)
    
    if 'aanakkatti' in note_l or 'palakkad' in note_l or 'mannarkkad' in note_l:
        upsert(tid, 'stop_vadakkencherry', hhmm(add(nech_t, 260)), 'estimated', 90)
        upsert(tid, 'stop_palakkad', hhmm(add(nech_t, 335)), 'estimated', 100)
        upsert(tid, 'stop_mannarkkad', hhmm(add(nech_t, 400)), 'estimated', 110)
        upsert(tid, 'stop_thavalam', hhmm(add(nech_t, 455)), 'estimated', 120)
        upsert(tid, 'stop_agali', hhmm(add(nech_t, 490)), 'estimated', 130)
        upsert(tid, 'stop_anaikatti', hhmm(add(nech_t, 530)), 'estimated', 140)
        
    if 'kozhikode' in note_l:
        # Thrissur to Kozhikode... let's use the offset. If Thrissur is Nech+210, and Kozhikode is normally Ernakulam+360 (approx). 
        # Using the standard +360 from Vyttila -> from Nech(+105) -> Kozhikode(+465 from Nech).
        # Let's check: Thrissur is 210. Kozhikode 465. Delta = 255 mins (4h15m). Matches real life.
        kozh_t = add(nech_t, 465)
        upsert(tid, 'stop_kozhikode', hhmm(kozh_t), 'estimated', 200)
        
        if 'sultan batheri' in note_l or 'sultan bathery' in note_l:
            # From Kozhikode gaps:
            upsert(tid, 'stop_thamarassery', hhmm(add(kozh_t, 45)), 'estimated', 210)
            upsert(tid, 'stop_adivaram', hhmm(add(kozh_t, 65)), 'estimated', 220)
            upsert(tid, 'stop_vythiri', hhmm(add(kozh_t, 100)), 'estimated', 230)
            upsert(tid, 'stop_kalpetta', hhmm(add(kozh_t, 120)), 'estimated', 240)
            upsert(tid, 'stop_sultan_bathery', hhmm(add(kozh_t, 155)), 'estimated', 250)

# Sort all trips again by departure_time to keep the DB clean
all_sorted = []
for tid in set(st['trip_id'] for st in data['stop_times']):
    sts = [st for st in data['stop_times'] if st['trip_id'] == tid]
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

print("\n=== Done injecting missing trips ===")
print('Stops:', len(data['stops']))
print('Trips:', len(data['trips']))
print('Stop-times:', len(data['stop_times']))
