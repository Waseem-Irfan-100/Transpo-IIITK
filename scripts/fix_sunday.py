import re

with open('d:/Projects/transpo/web/src/data/stops.js', 'r', encoding='utf-8') as f:
    content = f.read()

# First, remove the previously added busClass to reset
content = re.sub(r'busClass:\s*"[^"]+",\s*', '', content)

private_destinations = set()

def fix_bus(match):
    full_str = match.group(0)
    operator = match.group(1)
    type_ = match.group(2)
    dest = match.group(3)
    note_match = re.search(r'note:\s*"([^"]+)"', full_str)
    
    bclass = None
    new_note = None
    
    if type_ == 'private':
        private_destinations.add(dest)
        
    if note_match:
        note_text = note_match.group(1)
        if 'Fast Passenger (FP)' in note_text:
            bclass = 'FP'
            new_note = note_text.replace('Fast Passenger (FP)', '').strip(' ?·-')
        elif 'Ordinary (LS)' in note_text:
            bclass = 'LS'
            new_note = note_text.replace('Ordinary (LS)', '').strip(' ?·-')
        elif 'Super Fast (SF)' in note_text:
            bclass = 'SF'
            new_note = note_text.replace('Super Fast (SF)', '').strip(' ?·-')

    if type_ == 'ksrtc' and not bclass:
        d = dest.lower()
        if any(x in d for x in ['kozhikode', 'pathanamthitta', 'kumily', 'seethathode', 'anaikatti', 'porikallor']):
            bclass = 'SF'
        elif any(x in d for x in ['ernakulam', 'vyttila', 'mundakayam', 'ramapuram']):
            bclass = 'FP'
        else:
            bclass = 'LS'

    # Now replace the match with the new format
    # We reconstruct the line carefully
    
    # We will just replace it in the original string using regex replacement, but since we parsed it out, it's easier to just do it via sub on the whole file.
    
    pass

# Let's just do a simpler string replacement
lines = content.split('\n')
new_lines = []
for line in lines:
    if '{ time:' in line:
        # extract type and destination
        try:
            type_val = line.split('type: "')[1].split('"')[0]
            dest_val = line.split('destination: "')[1].split('"')[0]
            
            if type_val == 'private':
                private_destinations.add(dest_val)
                
            bclass = None
            if type_val == 'ksrtc':
                if 'Fast Passenger (FP)' in line:
                    bclass = 'FP'
                    line = line.replace('Fast Passenger (FP) ?? ', '').replace('Fast Passenger (FP)', '')
                elif 'Ordinary (LS)' in line:
                    bclass = 'LS'
                    line = line.replace('Ordinary (LS) ?? ', '').replace('Ordinary (LS)', '')
                elif 'Super Fast (SF)' in line:
                    bclass = 'SF'
                    line = line.replace('Super Fast (SF) ?? ', '').replace('Super Fast (SF)', '')
                else:
                    d = dest_val.lower()
                    if any(x in d for x in ['kozhikode', 'pathanamthitta', 'kumily', 'seethathode', 'anaikatti', 'porikallor']):
                        bclass = 'SF'
                    elif any(x in d for x in ['ernakulam', 'vyttila', 'mundakayam', 'ramapuram']):
                        bclass = 'FP'
                    else:
                        bclass = 'LS'
                
                # insert busClass right after type: "ksrtc"
                line = line.replace('type: "ksrtc", ', f'type: "ksrtc", busClass: "{bclass}", ')
                
                # Clean up any leftover '??' in notes
                line = line.replace('??', '·').replace(' ·  · ', ' · ')
        except Exception as e:
            pass
    new_lines.append(line)

with open('d:/Projects/transpo/web/src/data/stops.js', 'w', encoding='utf-8') as f:
    f.write('\n'.join(new_lines))

print("Private Destinations:", sorted(list(private_destinations)))
