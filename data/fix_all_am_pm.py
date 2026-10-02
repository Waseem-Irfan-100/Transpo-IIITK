import json
from datetime import datetime, timedelta

JSON_PATH = 'data/gtfs_buses.json'
with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

# 1. Delete duplicates
# trip_296 to trip_309 (Valavoor to Uzhavoor old AM ones)
# trip_319 to trip_327 (Valavoor to Pala duplicated AM ones)
to_delete = [f'trip_{i:03d}' for i in range(296, 310)] + [f'trip_{i:03d}' for i in range(319, 328)]

print(f"Deleting {len(to_delete)} duplicate trips...")
data['trips'] = [t for t in data['trips'] if t['id'] not in to_delete]
data['stop_times'] = [st for st in data['stop_times'] if st['trip_id'] not in to_delete]

# 2. Shift +12 hours for Valavoor to Pala PM trips (trip_341 to trip_362)
to_shift = [f'trip_{i:03d}' for i in range(341, 363)]
def shift_time(t_str):
    if not t_str: return t_str
    try:
        dt = datetime.strptime(t_str, '%H:%M')
        # Only shift if it is strictly before 12:00
        if dt.hour < 12:
            return (dt + timedelta(hours=12)).strftime('%H:%M')
        return t_str
    except:
        return t_str

shifted = 0
for st in data['stop_times']:
    if st['trip_id'] in to_shift:
        old = st.get('departure_time')
        st['departure_time'] = shift_time(st.get('departure_time'))
        st['arrival_time'] = st['departure_time']
        shifted += 1
print(f"Shifted times for {shifted} stop_times in Valavoor->Pala PM trips.")

# 3. Inject the missing Thrissur trips
trip_ids = [int(t['id'].split('_')[1]) for t in data['trips'] if t['id'].startswith('trip_')]
next_trip_num = max(trip_ids) + 1 if trip_ids else 1

def hhmm(dt): return dt.strftime('%H:%M')
def parse(s):
    if not s: return None
    try: return datetime.strptime(s.strip().upper(), '%H:%M')
    except: pass
    return None
def add(dt, mins): return dt + timedelta(minutes=mins)

def create_trip(op, note, bclass):
    global next_trip_num
    tid = f"trip_{next_trip_num:03d}"
    next_trip_num += 1
    
    data['trips'].append({
        "id": tid,
        "route_id": "route_3",
        "service_id": "service_1",
        "trip_headsign": note,
        "direction_id": 0,
        "shape_id": "shape_1",
        "operator": op,
        "bus_class": bclass,
        "note": note,
        "direction": "3"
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

print("Injecting missing Nechiphuzhoor -> Thrissur PM trips...")

missing_trips = [
    ("08:10", "KSRTC", "Thrissur, Kozhikode", "SF"),
    ("15:55", "KSRTC", "Thrissur, Palakkad, Mannarkkad", "FP"),
    ("16:20", "KSRTC", "Thrissur, Kozhikode, Perikkalloor", "SF"),
    ("18:35", "KSRTC", "Thrissur, Kozhikode", "SF")
]

for t_str, op, note, bclass in missing_trips:
    tid = create_trip(op, note, bclass)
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
    
    if 'palakkad' in note_l or 'mannarkkad' in note_l:
        upsert(tid, 'stop_vadakkencherry', hhmm(add(nech_t, 260)), 'estimated', 90)
        upsert(tid, 'stop_palakkad', hhmm(add(nech_t, 335)), 'estimated', 100)
        upsert(tid, 'stop_mannarkkad', hhmm(add(nech_t, 400)), 'estimated', 110)
        
    if 'kozhikode' in note_l:
        kozh_t = add(nech_t, 465)
        upsert(tid, 'stop_kozhikode', hhmm(kozh_t), 'estimated', 200)

        if 'perikkalloor' in note_l:
            # Let's say perikkalloor is 60 mins from Kozhikode
            upsert(tid, 'stop_perikkalloor', hhmm(add(kozh_t, 60)), 'estimated', 210)


# Sort all trips again by departure_time to keep the DB clean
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

print("\nDone! Data fixed and cleanly sorted.")
