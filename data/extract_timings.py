import json

with open('d:\\Projects\\transpo\\web\\src\\data\\stops.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

current_id = None
results = []
for line in lines:
    line = line.strip()
    if line.startswith('id: '):
        # Extract ID (handling both 'id: "name"' and 'id: "name",')
        current_id = line.split('"')[1]
    elif 'journeyMins' in line:
        results.append(f'{current_id}: {line}')

for r in results:
    if not r.endswith(' 5,'):
        print(r)
