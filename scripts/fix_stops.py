import re

def assign_class(dest):
    dest = dest.lower()
    if any(x in dest for x in ['kozhikode', 'pathanamthitta', 'kumily', 'seethathode', 'anaikatti', 'porikallor']):
        return 'SF'
    elif any(x in dest for x in ['ernakulam', 'vyttila', 'mundakayam', 'ramapuram']):
        return 'FP'
    else:
        return 'LS'

def repl(match):
    prefix = match.group(1)
    dest = match.group(2)
    bclass = assign_class(dest)
    return f'{prefix}busClass: "{bclass}", destination: "{dest}"'

with open('d:/Projects/transpo/web/src/data/stops.js', 'r', encoding='utf-8') as f:
    content = f.read()

new_content = re.sub(r'(type:\s*"ksrtc",\s*)destination:\s*"([^"]+)"', repl, content)

with open('d:/Projects/transpo/web/src/data/stops.js', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Done updating stops.js!")
