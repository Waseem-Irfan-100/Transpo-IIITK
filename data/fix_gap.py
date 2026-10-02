import json
from datetime import datetime, timedelta

JSON_PATH = 'data/gtfs_buses.json'
with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

def hhmm(dt): return dt.strftime('%H:%M')
def parse(s):
    if not s: return None
    try: return datetime.strptime(s.strip().upper(), '%H:%M')
    except: return None
def add(dt, mins): return dt + timedelta(minutes=mins)

updated_trips = 0

for tid in set(st['trip_id'] for st in data['stop_times']):
    sts = [st for st in data['stop_times'] if st['trip_id'] == tid]
    sts.sort(key=lambda x: x['sequence'])
    
    stops = [st['stop_id'] for st in sts]
    if 'stop_uzhavoor' in stops and 'stop_koothattukulam' in stops:
        u_idx = stops.index('stop_uzhavoor')
        k_idx = stops.index('stop_koothattukulam')
        
        u_time = parse(sts[u_idx].get('departure_time'))
        k_time = parse(sts[k_idx].get('departure_time'))
        
        if not u_time or not k_time: continue
        
        if u_idx < k_idx:
            # Uzhavoor -> Koothattukulam
            expected_k_time = add(u_time, 30)
            diff = (expected_k_time - k_time).total_seconds() / 60
            if diff != 0:
                # Shift Koothattukulam and ALL stops after it
                for st in sts[k_idx:]:
                    old_t = parse(st.get('departure_time'))
                    if old_t:
                        new_t = hhmm(add(old_t, int(diff)))
                        st['departure_time'] = new_t
                        st['arrival_time'] = new_t
                updated_trips += 1
                
        else:
            # Koothattukulam -> Uzhavoor
            expected_k_time = add(u_time, -30)
            diff = (expected_k_time - k_time).total_seconds() / 60
            if diff != 0:
                # Shift Koothattukulam and ALL stops BEFORE it
                for st in sts[:k_idx+1]:
                    old_t = parse(st.get('departure_time'))
                    if old_t:
                        new_t = hhmm(add(old_t, int(diff)))
                        st['departure_time'] = new_t
                        st['arrival_time'] = new_t
                updated_trips += 1

# Save back to json
with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Updated {updated_trips} trips to have a 30 min gap between Koothattukulam and Uzhavoor.")
