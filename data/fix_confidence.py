import json

with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

print("Checking Nechiphuzhoor and Valavoor confidence...")
count = 0
for st in data['stop_times']:
    if st['stop_id'] in ['stop_nechiphuzhoor', 'stop_valavoor']:
        if st.get('time_confidence') != 'observed' and st.get('departure_time'):
            print(f"Trip {st['trip_id']} - {st['stop_id']} has confidence: {st.get('time_confidence')} instead of observed.")
            count += 1
            st['time_confidence'] = 'observed'

print(f"\nFound and fixed {count} instances.")

with open('data/gtfs_buses.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
