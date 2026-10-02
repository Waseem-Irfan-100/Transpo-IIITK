import json

JSON_PATH = 'data/gtfs_buses.json'
with open(JSON_PATH, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

updated_ksrtc = 0
updated_private = 0

for trip in data['trips']:
    op = (trip.get('operator') or '').strip()
    
    # Check if the operator is KSRTC
    if op.upper() == 'KSRTC':
        # Check current class
        cls = trip.get('bus_class')
        note = (trip.get('note') or '').upper()
        
        # Determine class if not explicitly set
        if not cls:
            if 'SF' in note: cls = 'SF'
            elif 'FP' in note: cls = 'FP'
            elif 'LS' in note: cls = 'LS'
            else: cls = 'LS' # Default for KSRTC
            
        if trip.get('bus_class') != cls:
            trip['bus_class'] = cls
            updated_ksrtc += 1
            
    else:
        # Non-KSRTC operator -> Private
        if trip.get('bus_class') != 'Private':
            trip['bus_class'] = 'Private'
            updated_private += 1

with open(JSON_PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Updated {updated_ksrtc} KSRTC buses with missing classes (defaulting to LS).")
print(f"Updated {updated_private} Private buses.")
