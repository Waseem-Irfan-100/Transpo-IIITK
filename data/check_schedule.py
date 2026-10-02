import json
import re
from datetime import datetime

with open('data/gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

# Parse time string to datetime to compare easily
def parse_time(t_str, prev_t=None):
    t_str = t_str.strip().lower()
    is_pm = 'pm' in t_str
    is_am = 'am' in t_str
    for fmt in ('%I:%M %p', '%H:%M', '%I.%M %p', '%I:%M%p'):
        try:
            parsed = datetime.strptime(t_str.replace(' am', ' am').replace(' pm', ' pm').upper(), fmt)
            if not is_am and not is_pm and parsed.hour < 12 and prev_t and prev_t.hour >= 12:
                # If we are already in the afternoon, assume 1:15 is PM
                parsed = parsed.replace(hour=parsed.hour + 12)
            return parsed
        except ValueError:
            pass
    return None

def format_time(dt):
    return dt.strftime('%H:%M') if dt else None

# Pre-process DB into searchable lists
db_nech_to_pala = []
db_val_to_uzh = []
db_val_to_pala = []
db_nech_to_ern = []
db_nech_to_tsr = []

for trip in data['trips']:
    tid = trip['id']
    op = trip.get('operator', '').lower()
    note = (trip.get('note') or '').lower()
    
    # Get stop times
    sts = {st['stop_id']: parse_time(st.get('departure_time')) 
           for st in data['stop_times'] 
           if st['trip_id'] == tid and st.get('departure_time')}
    
    if 'stop_nechiphuzhoor' in sts:
        nt = format_time(sts['stop_nechiphuzhoor'])
        if 'stop_pala' in sts and sts['stop_pala'] and sts['stop_nechiphuzhoor']:
            if sts['stop_pala'] > sts['stop_nechiphuzhoor']:
                db_nech_to_pala.append((nt, tid, op, note))
            else:
                db_nech_to_ern.append((nt, tid, op, note))
        elif any(k in note for k in ['ernakulam', 'vyttila', 'thrissur', 'kozhikode']):
            db_nech_to_ern.append((nt, tid, op, note))
            
    if 'stop_valavoor' in sts:
        vt = format_time(sts['stop_valavoor'])
        if 'stop_uzhavoor' in sts and sts['stop_uzhavoor'] and sts['stop_valavoor']:
            if sts['stop_uzhavoor'] > sts['stop_valavoor']:
                db_val_to_uzh.append((vt, tid, op, note))
            else:
                db_val_to_pala.append((vt, tid, op, note))

# Helper to check if a specific time exists in the DB list
def check_list(name, expected_list, db_list):
    print(f"\n=== Checking {name} ===")
    db_dict = {t[0]: t for t in db_list if t[0]}
    
    missing = []
    matched = []
    
    prev_t = None
    for time_str, raw_text in expected_list:
        pt = parse_time(time_str, prev_t)
        if pt: prev_t = pt
        if not pt:
            print(f"Failed to parse time: {time_str}")
            continue
        formatted_t = format_time(pt)
        
        # Look for exact match or +/- 5 mins
        found = False
        for offset in [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5]:
            check_t = format_time(datetime(2000, 1, 1, pt.hour, pt.minute) + __import__('datetime').timedelta(minutes=offset))
            if check_t in db_dict:
                matched.append((formatted_t, raw_text, db_dict[check_t]))
                found = True
                break
        
        if not found:
            missing.append((formatted_t, raw_text))
            
    print(f"Matched {len(matched)} / {len(expected_list)} schedules.")
    if missing:
        print("Missing in DB:")
        for m in missing:
            print(f"  {m[0]} - {m[1]}")
    else:
        print("All matched!")


# Parse user data 
nech_to_pala = [
    ("6:28 AM", "St Rocky's"), ("6:30 AM", "KSRTC"), ("6:38 AM", "Devamatha"), ("6:50 AM", "St Rocky's"), 
    ("7:00 AM", "St.Thomas (Pala, Kottayam)"), ("7:05 AM", "KSRTC"), ("7:15 AM", "KSRTC"), ("7:25 AM", "St Rocky's"), 
    ("7:35 AM", "KSRTC FP (Pala,Seethathodu)"), ("7:45 AM", "St Rocky's"), ("8:05 AM", "St Rocky's"), 
    ("8:10 AM", "KSRTC LS (Pala,Pathanamthitta)"), ("8:20 AM", "St Rocky's"), ("8:30 AM", "St Rocky's"), 
    ("8:32 AM", "KSRTC (Pala, Kottayam)"), ("8:50 AM", "St Rocky's"), ("9:00 AM", "St Rocky's"), ("9:05 AM", "KSRTC"), 
    ("9:10 AM", "KSRTC (Pala,Kottayam)"), ("9:15 AM", "Devamatha"), ("9:28 AM", "St Rocky's"), ("9:30 AM", "KSRTC"), 
    ("9:40 AM", "KSRTC (Pala, Kottayam)"), ("9:42 AM", "KSRTC (Pala, Kumily)"), ("9:48 AM", "St Rocky's"), 
    ("10:02 AM", "Allons"), ("10:05 AM", "KSRTC"), ("10:20 AM", "Sivaparvathi"), ("10:30 AM", "St Rocky's"), 
    ("10:35 AM", "KSRTC"), ("10:40 AM", "KSRTC"), ("10:50 AM", "St Rocky's"), ("11:00 AM", "St Rocky's"), 
    ("11:15 AM", "St thomas"), ("11:17 AM", "KSRTC"), ("11:25 AM", "St Rocky's"), ("11:35 AM", "KSRTC"), 
    ("11:45 AM", "St Rocky's"), ("11:55 AM", "KSRTC"), ("12:07 PM", "St Rocky's"), ("12:15 PM", "Devamatha"), 
    ("12:20 PM", "KSRTC"), ("12:40 PM", "St Rocky's"), ("12:55 PM", "St Rocky's"), ("1:05 PM", "St Rocky's"), 
    ("1:25 PM", "St Rocky's"), ("1:27 PM", "St Rocky's"), ("1:40 PM", "KSRTC FP (Pala,Mundakayam)"), 
    ("1:50 PM", "St Rocky's"), ("2:10 PM", "St Rocky's"), ("2:10 PM", "KSRTC SF (Pala)"), ("2:20 PM", "St Rocky's"), 
    ("2:22 PM", "KSRTC"), ("2:35 PM", "St Rocky's"), ("2:43 PM", "Allons"), ("2:45 PM", "KSRTC"), 
    ("2:53 PM", "Sivaparvathy"), ("2:55 PM", "KSRTC FP (Pala, Kumily,Thekkady"), ("3:05 PM", "KSRTC"), 
    ("3:20 PM", "Devamatha"), ("3:22 PM", "Thusharam(Pala, Kumily, Thekkady)"), ("3:40 PM", "St Rocky's"), 
    ("3:45 PM", "KSRTC FP (Pala, Erumely, Thulapalli)"), ("3:52 PM", "St. Thomas(Pala, Kottayam)"), 
    ("3:55 PM", "KMS (Erumely, Thulapalli)"), ("3:57 PM", "KSRTC"), ("4:00 PM", "St Rocky's"), ("4:20 PM", "St Rocky's"), 
    ("4:25 PM", "KSRTC"), ("4:40 PM", "St Rocky's"), ("4:42 PM", "KSRTC"), ("5:05 PM", "St Rocky's"), 
    ("5:15 PM", "KSRTC FP (Erumely, Ranni)"), ("5:17 PM", "St Rocky's"), ("5:28 PM", "KSRTC"), 
    ("5:30 PM", "KSRTC FP (Vagamon, Kattapana)"), ("5:35 PM", "St Rocky's"), ("5:52 PM", "St Rocky's"), 
    ("6:10 PM", "Devamatha"), ("6:15 PM", "KSRTC"), ("6:30 PM", "St Rocky's"), ("6:32 PM", "KSRTC (Vagamon)"), 
    ("7:00 PM", "Sivaparvathy"), ("7:05 PM", "KSRTC"), ("7:10 PM", "KSRTC"), ("7:30 PM", "KSRTC (Pala, Ponkunnam)"), 
    ("8:00 PM", "KSRTC FP (Pala, Ponkunnam)"), ("8:45 PM", "KSRTC")
]

val_to_uzh = [
    ("5:30 am", "KSRTC FP (Ernakulam, Guruvayoor, Kozhikode)"), ("6:05 am", "KSRTC FP (Koothattukulam, Ernakulam, Amrutha Hospital)"),
    ("6:10 am", "KSRTC FP (Thrissur)"), ("6:15 am", "KSRTC LS (Vytilla, Guruvayoor)"), ("6:35 am", "St George (Vyttila)"),
    ("6:50 am", "Edens (Vytilla)"), ("7:25 am", "KSRTC (Koothattukulam)"), ("7:40 am", "KSRTC LS (Vytilla, High Court)"),
    ("7:55 am", "Christuraj (Piravom)"), ("8:25 am", "Christuraj ( Koothattukulam )"), ("8:30 am", "Christin (Vytilla)"),
    ("8:45 am", "KSRTC FP (Vytilla)"), ("8:45 am", "Christuraj ( Uzhavoor )"), ("8:55 am", "Sreelakshmi (Vyttila)"),
    ("9:05 am", "St Mary (Uzhavoor)"), ("9:20 am", "Christuraj ( Koothattukulam )"), ("9:50 am", "Sivaparvathy (Vaikom)"),
    ("10:20 am", "Christuraj ( Koothattukulam )"), ("10:35 am", "St Mary ( piravom)"), ("10:50 am", "KSRTC SF ( Thrissur, Kozhikode)"),
    ("11:00 am", "Christuraj (Uzhavoor)"), ("11:20 am", "Christuraj (Koothattukulam)"), ("11:35 am", "Christuraj ( Piravom)"),
    ("12:05 pm", "Christuraj (Koothattukulam )"), ("12:30 pm", "KSRTC FP (Thrissur)"), ("1:15 pm", "Christuraj (Koothattukulam)"),
    ("1:35 pm", "St Mary (Piravom)"), ("1:45 pm", "St George (Vyttila)"), ("2:05 pm", "Christuraj (Koothattukulam )"),
    ("2:10 pm", "KSRTC FP (Thrissur)"), ("2:45 pm", "Christuraj (Koothattukulam)"), ("3:15 pm", "Christuraj (Koothattukulam)"),
    ("3:50 pm", "Christuraj (Piravom)"), ("4:15 pm", "Christin (Vytilla)"), ("4:25 pm", "Christuraj ( Uzhavoor )"),
    ("4:30 pm", "Sivaparvathy (Vaikom )"), ("4:40 pm", "KSRTC FP (Thrissur, Palakkad)"), ("4:45 pm", "Christuraj (Koothattukulam)"),
    ("5:05 pm", "KSRTC (Koothattukulam)"), ("5:20 pm", "KSRTC LS (Ernakulam)"), ("5:25 pm", "Christuraj (Koothattukulam)"),
    ("5:30 pm", "Kuzhithottu (Uzhavoor)"), ("5:50 pm", "Christuraj (Koothattukulam)"), ("6:10 pm", "St Mary (Piravom)"),
    ("6:15 pm", "KSRTC FP (Thrissur, Kozhikode, Kannur)"), ("6:45 pm", "Christuraj (Uzhavoor)"), ("7:00 pm", "Christuraj (Uzhavoor)"),
    ("7:20 pm", "Christuraj (Uzhavoor... Last Bus)")
]

val_to_pala = [
    ("6:45 am", "Christuraj"), ("7:00 am", "KSRTC"), ("7:20 am", "Christuraj"), ("7:45 am", "Christuraj"),
    ("8:10 am", "Christuraj"), ("8:20 am", "Christuraj"), ("8:25 am", "KSRTC FP (Kanjirapally-Mundakkayam)"),
    ("8:30 am", "KSRTC LS (Kumily)"), ("8:45 am", "Shivaparvathy"), ("9:05 am", "KSRTC"), ("9:10 am", "KSRTC LS (Vagamon-Kattapana)"),
    ("9:45 am", "KSRTC FP (Pala)"), ("9:50 am", "Christuraj"), ("10:15 am", "Christuraj"), ("10:35 am", "Christuraj"),
    ("11:05 am", "Christuraj"), ("11:30 am", "Christuraj"), ("11:35 am", "ST George (Pala- Erattupetta)"),
    ("11:55 am", "Kuzhithottu"), ("12:25 pm", "Christuraj"), ("12:40 pm", "KSRTC FP"), ("12:45 pm", "Christuraj"),
    ("1:15 pm", "Christuraj"), ("1:30 pm", "Christin"), ("2:00 pm", "Christuraj"), ("2:15 pm", "Sreelakshmi (Ponkunnam - Mundakkayam)"),
    ("2:40 pm", "Christuraj"), ("3:10 pm", "Sivaparvathy"), ("3:35 pm", "Christuraj"), ("4:00 pm", "Christuraj"),
    ("4:30 pm", "Christuraj"), ("4:50 pm", "Christuraj"), ("5:03 pm", "Christuraj"), ("5:05 pm", "KSRTC (IIIT - Pala)"),
    ("5:10 pm", "Kunnumell"), ("5:30 pm", "Christuraj"), ("5:45 pm", "KSRTC FP (Ranni)"), ("6:05 pm", "Christuraj"),
    ("6:25 pm", "Christuraj"), ("6:50 pm", "Christuraj"), ("6:52 pm", "St George (Erattupetta - Kanjirapally)"),
    ("7:40 pm", "KSRTC LS (Ponnkunnam - Erumely)"), ("8:10 pm", "Christin (Pala - Erattupetta)"), ("8:50 pm", "KSRTC FP (Last Bus)")
]

ern_val = [
    ("5:25 am", "ksrtc FP Ernakulam, Guruvayoor, Kozhikode"), ("6:05 am", "ksrtc FP Ernakulam, Amrutha Hospital"),
    ("6:15 am", "ksrtc LS Ernakulam, Guruvayoor"), ("6:35 am", "St. George (Private) VYTTILA"),
    ("6:50 am", "Kunnumel (Private) VYTTILA"), ("7:35 am", "ksrtc LS VYTTILA, High court"),  # NOTE: 7:35 is 7:40 in val_to_uzh
    ("8:30 am", "Christin (private) VYTTILA"), ("8:45 am", "ksrtc FP VYTTILA"), ("8:55 am", "Sree lakshmi (private) VYTTILA"),
    ("1:45 pm", "St. George (private) VYTTILA"), ("4:15 pm", "Christin (private) VYTTILA"), ("5:20 pm", "ksrtc LS ERNAKULAM")
]

ern_nech = [
    ("6.20 am", "ksrtc LS VYTTILA"), ("7.10 am", "ksrtc Fp Ernakulam"), ("7.30 am", "ksrtc Fp Ernakulam"),
    ("7.40 am", "ksrtc Fp Ernakulam"), ("7.50 am", "ksrtc LS VYTTILA"), ("8.00 am", "ksrtc LS VYTTILA"),
    ("8.15 am", "ksrtc LS VYTTILA"), ("8.45 am", "ksrtc Fp Ernakulam"), ("9.10 am", "Thusharam (private) VYTTILA"),
    ("9.15 am", "ksrtc Fp Ernakulam"), ("9.45 am", "ksrtc LS VYTTILA"), ("9.55 am", "ksrtc Fp VYTTILA"),
    ("10.10 am", "KMS (Private) VYTTILA"), ("10.30 am", "ksrtc LS VYTTILA"), ("10.50 am", "ksrtc LS VYTTILA"),
    ("11.30 am", "ksrtc LS VYTTILA"), ("11.55 am", "ksrtc LS VYTTILA"), ("12.20 pm", "ksrtc LS VYTTILA"),
    ("12.55 pm", "ksrtc LS VYTTILA"), ("1.25 pm", "ksrtc LS VYTTILA"), ("1.55 pm", "ksrtc LS VYTTILA"),
    ("2.30 pm", "ksrtc LS VYTTILA"), ("2.50 pm", "ksrtc LS VYTTILA"), ("3.10 pm", "ksrtc LS VYTTILA"),
    ("3.15 pm", "ksrtc FP VYTTILA"), ("3.40 pm", "ksrtc LS VYTTILA"), ("4.00 pm", "ksrtc LS VYTTILA"),
    ("4.25 pm", "ksrtc LS VYTTILA"), ("5.10 pm", "ksrtc LS VYTTILA"), ("5.25 pm", "ksrtc LS VYTTILA"),
    ("6.00 pm", "ksrtc LS Ernakulam"), ("6.30 pm", "ksrtc LS Ernakulam"), ("6.40 pm", "ksrtc SF ERNAKULAM, TRISSUR, KOZHIKODE")
]

tsr_val = [
    ("6.10 am", "ksrtc FP TRISSUR"), ("10.50 am", "ksrtc SF TRISSUR, KOZHIKODE"),
    ("12.30 pm", "ksrtc FP TRISSUR"), ("2.10 pm", "ksrtc FP TRISSUR"),
    ("4.40 pm", "ksrtc FP TRISSUR, PALAKKAD"), ("6.15 pm", "ksrtc FP TRISSUR, Kozhikode, kannur, kudiyanmala")
]

tsr_nech = [
    ("5.10 am", "ksrtc Fp Trissur,Aanakkatti"), ("5.50 am", "ksrtc Fp Trissur, Kozhikode"),
    ("7.20 am", "ksrtc SF Trissur, Kozhikode,Sultan Batheri"), ("8.10 am", "ksrtc SF Trissur, Kozhikode"),
    ("3.55 pm", "ksrtc Fp Trissur, palakkad, Mannarkkad"), ("4.20 pm", "Ksrtc SF Trissur, Kozhikode, perikkalloor"),
    ("6.35 pm", "ksrtc SF Trissur, Kozhikode")
]


check_list("Nechiphuzhoor to Pala", nech_to_pala, db_nech_to_pala)
check_list("Valavoor to Uzhavoor", val_to_uzh, db_val_to_uzh)
check_list("Valavoor to Pala", val_to_pala, db_val_to_pala)
check_list("Ernakulam from Valavoor", ern_val, db_val_to_uzh) # these are subset of val_to_uzh
check_list("Ernakulam from Nechiphuzhoor", ern_nech, db_nech_to_ern)
check_list("Thrissur from Valavoor", tsr_val, db_val_to_uzh) # these are subset of val_to_uzh
check_list("Thrissur from Nechiphuzhoor", tsr_nech, db_nech_to_ern)

