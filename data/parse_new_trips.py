"""
parse_new_trips.py
==================
Parses the two new raw trip blocks:
  1. Nechiphuzhoor → Pala bus timings  (route_1 direction)
  2. Valavoor → Pala / Valavoor → Uzhavoor bus timings  (route_2 both directions)

All times are treated as times at the named stop.
Full stop sequences and estimated times are computed from segment durations.

ROUTE 1:  Koothattukulam → Ramapuram → Nechiphuzhoor → Pala
ROUTE 2:  Koothattukulam → Uzhavoor → Valavoor → Pala  (and reverse)

Segment durations used for time estimation:
  Koothattukulam → Ramapuram:  30 min
  Ramapuram → Nechiphuzhoor:    10 min (KSRTC), 15 min (private)
  Nechiphuzhoor → Pala:         15 min

  Pala → Valavoor:             15 min
  Valavoor → Uzhavoor:          8 min
  Uzhavoor → Koothattukulam:   35 min
  Koothattukulam → Uzhavoor:   35 min
  Uzhavoor → Valavoor:          8 min
  Valavoor → Pala:             15 min
"""

import json, re, os
from datetime import datetime, timedelta

# ── helpers ──────────────────────────────────────────────────────────────────
def to_hhmm(dt: datetime) -> str:
    return dt.strftime("%H:%M")

def parse_time(s: str) -> datetime:
    """Parse 'H:MM AM/PM' or 'HH:MM' into a datetime (date portion is today, irrelevant)."""
    s = s.strip()
    for fmt in ("%I:%M %p", "%H:%M"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    raise ValueError(f"Cannot parse time: {s!r}")

def add_min(dt: datetime, mins: int) -> datetime:
    return dt + timedelta(minutes=mins)

def is_ksrtc(operator: str) -> bool:
    return operator.strip().upper().startswith("KSRTC")

# ── segment durations ─────────────────────────────────────────────────────────
# Route 1 (Koothattukulam → Ramapuram → Nechiphuzhoor → Pala) - all →
SEG_R1 = {
    "koothattukulam_to_ramapuram":   30,
    "ramapuram_to_nechiphuzhoor_ksrtc": 10,
    "ramapuram_to_nechiphuzhoor_priv":  15,
    "nechiphuzhoor_to_pala":          15,
}

# Route 2 (Koothattukulam → Uzhavoor → Valavoor → Pala) both directions
SEG_R2 = {
    "koothattukulam_to_uzhavoor":    35,
    "uzhavoor_to_valavoor":           8,
    "valavoor_to_pala":              15,
    "pala_to_valavoor":              15,
    "valavoor_to_uzhavoor":           8,
    "uzhavoor_to_koothattukulam":    35,
}

# ── ROUTE 1: Nechiphuzhoor → Pala raw data ────────────────────────────────────
NECHIPUZHOOR_TO_PALA_RAW = """
6:28 AM - St Rocky's
6:30 AM - KSRTC
6:38 AM - Devamatha
6:50 AM - St Rocky's
7:00 AM - St.Thomas (Pala, Kottayam)
7:05 AM - KSRTC
7:15 AM - KSRTC
7:25 AM - St Rocky's
7:35 AM - KSRTC FP (Pala,Seethathodu)
7:45 AM - St Rocky's
8:05 AM - St Rocky's
8:10 AM - KSRTC LS (Pala,Pathanamthitta)
8:20 AM - St Rocky's
8:30 AM - St Rocky's
8:32 AM - KSRTC (Pala, Kottayam)
8:50 AM - St Rocky's
9:00 AM - St Rocky's
9:05 AM - KSRTC
9:10 AM - KSRTC (Pala,Kottayam)
9:15 AM - Devamatha
9:28 AM - St Rocky's
9:30 AM - KSRTC
9:40 AM - KSRTC (Pala, Kottayam)
9:42 AM - KSRTC (Pala, Kumily)
9:48 AM - St Rocky's
10:02 AM - Allons
10:05 AM - KSRTC
10:20 AM - Sivaparvathi
10:30 AM - St Rocky's
10:35 AM - KSRTC
10:40 AM - KSRTC
10:50 AM - St Rocky's
11:00 AM - St Rocky's
11:15 AM - St thomas
11:17 AM - KSRTC
11:25 AM - St Rocky's
11:35 AM - KSRTC
11:45 AM - St Rocky's
11:55 AM - KSRTC
12:07 PM - St Rocky's
12:15 PM - Devamatha
12:20 PM - KSRTC
12:40 PM - St Rocky's
12:55 PM - St Rocky's
1:05 PM - St Rocky's
1:25 PM - St Rocky's
1:27 PM - St Rocky's
1:40 PM - KSRTC FP (Pala,Mundakayam)
1:50 PM - St Rocky's
2:10 PM - St Rocky's
2:10 PM - KSRTC SF (Pala)
2:20 PM - St Rocky's
2:22 PM - KSRTC
2:35 PM - St Rocky's
2:43 PM - Allons
2:45 PM - KSRTC
2:53 PM - Sivaparvathy
2:55 PM - KSRTC FP (Pala, Kumily,Thekkady)
3:05 PM - KSRTC
3:20 PM - Devamatha
3:22 PM - Thusharam(Pala, Kumily, Thekkady)
3:40 PM - St Rocky's
3:45 PM - KSRTC FP (Pala, Erumely, Thulapalli)
3:52 PM - St. Thomas(Pala, Kottayam)
3:55 PM - KMS (Erumely, Thulapalli)
3:57 PM - KSRTC
4:00 PM - St Rocky's
4:20 PM - St Rocky's
4:25 PM - KSRTC
4:40 PM - St Rocky's
4:42 PM - KSRTC
5:05 PM - St Rocky's
5:15 PM - KSRTC FP (Erumely, Ranni)
5:17 PM - St Rocky's
5:28 PM - KSRTC
5:30 PM - KSRTC FP (Vagamon, Kattapana)
5:35 PM - St Rocky's
5:52 PM - St Rocky's
6:10 PM - Devamatha
6:15 PM - KSRTC
6:30 PM - St Rocky's
6:32 PM - KSRTC (Vagamon)
7:00 PM - Sivaparvathy
7:05 PM - KSRTC
7:10 PM - KSRTC
7:30 PM - KSRTC (Pala, Ponkunnam)
8:00 PM - KSRTC FP (Pala, Ponkunnam)
8:45 PM - KSRTC
"""

# ── ROUTE 2: Valavoor → Uzhavoor (Koothattukulam direction) ──────────────────
VALAVOOR_TO_UZHAVOOR_RAW = """
5:30 am - KSRTC FP (Ernakulam, Guruvayoor, Kozhikode)
6:05 - KSRTC FP (Koothattukulam, Ernakulam, Amrutha Hospital)
6:10 - KSRTC FP (Thrissur)
6:15 - KSRTC LS (Vytilla, Guruvayoor)
6:35 - St George (Vyttila)
6:50 - Edens (Vytilla)
7:25 - KSRTC (Koothattukulam)
7:40 - KSRTC LS (Vytilla, High Court)
7:55 - Christuraj (Piravom)
8:25 - Christuraj (Koothattukulam)
8:30 - Christin (Vytilla)
8:45 - KSRTC FP (Vytilla)
8:45 - Christuraj (Uzhavoor)
8:55 - Sreelakshmi (Vyttila)
9:05 - St Mary (Uzhavoor)
9:20 - Christuraj (Koothattukulam)
9:50 - Sivaparvathy (Vaikom)
10:20 - Christuraj (Koothattukulam)
10:35 - St Mary (piravom)
10:50 - KSRTC SF (Thrissur, Kozhikode)
11:00 - Christuraj (Uzhavoor)
11:20 - Christuraj (Koothattukulam)
11:35 - Christuraj (Piravom)
12:05 - Christuraj (Koothattukulam)
12:30 - KSRTC FP (Thrissur)
1:15 - Christuraj (Koothattukulam)
1:35 - St Mary (Piravom)
1:45 - St George (Vyttila)
2:05 - Christuraj (Koothattukulam)
2:10 - KSRTC FP (Thrissur)
2:45 - Christuraj (Koothattukulam)
3:15 - Christuraj (Koothattukulam)
3:50 - Christuraj (Piravom)
4:15 - Christin (Vytilla)
4:25 - Christuraj (Uzhavoor)
4:30 - Sivaparvathy (Vaikom)
4:40 - KSRTC FP (Thrissur, Palakkad)
4:45 - Christuraj (Koothattukulam)
5:05 - KSRTC (Koothattukulam)
5:20 - KSRTC LS (Ernakulam)
5:25 - Christuraj (Koothattukulam)
5:30 - Kuzhithottu (Uzhavoor)
5:50 - Christuraj (Koothattukulam)
6:10 - St Mary (Piravom)
6:15 - KSRTC FP (Thrissur, Kozhikode, Kannur)
6:45 - Christuraj (Uzhavoor)
7:00 - Christuraj (Uzhavoor)
7:20 - Christuraj (Uzhavoor Last Bus)
"""

# ── ROUTE 2: Valavoor → Pala ──────────────────────────────────────────────────
VALAVOOR_TO_PALA_RAW = """
6:45 - Christuraj
7:00 - KSRTC
7:20 - Christuraj
7:45 - Christuraj
8:10 - Christuraj
8:20 - Christuraj
8:25 - KSRTC FP (Kanjirapally-Mundakkayam)
8:30 - KSRTC LS (Kumily)
8:45 - Shivaparvathy
9:05 - KSRTC
9:10 - KSRTC LS (Vagamon-Kattapana)
9:45 - KSRTC FP (Pala)
9:50 - Christuraj
10:15 - Christuraj
10:35 - Christuraj
11:05 - Christuraj
11:30 - Christuraj
11:35 - ST George (Pala-Erattupetta)
11:55 - Kuzhithottu
12:25 - Christuraj
12:40 - KSRTC FP
12:45 - Christuraj
1:15 - Christuraj
1:30 - Christin
2:00 - Christuraj
2:15 - Sreelakshmi (Ponkunnam-Mundakkayam)
2:40 - Christuraj
3:10 - Sivaparvathy
3:35 - Christuraj
4:00 - Christuraj
4:30 - Christuraj
4:50 - Christuraj
5:03 - Christuraj
5:05 - KSRTC (IIIT-Pala)
5:10 - Kunnumell
5:30 - Christuraj
5:45 - KSRTC FP (Ranni)
6:05 - Christuraj
6:25 - Christuraj
6:50 - Christuraj
6:52 - St George (Erattupetta-Kanjirapally)
7:40 - KSRTC LS (Ponnkunnam-Erumely)
8:10 - Christin (Pala-Erattupetta)
8:50 - KSRTC FP (Last Bus valavoor to pala)
"""

# ── parser ────────────────────────────────────────────────────────────────────
LINE_RE = re.compile(
    r"^[•*]?\s*"                         # optional bullet
    r"(\d{1,2}:\d{2}(?:\s*[AaPp][Mm])?)"  # time  (group 1)
    r"\s*[--]\s*"
    r"(.+)$"                              # rest  (group 2)
)

def clean_operator(raw: str) -> tuple[str, str, str]:
    """
    Returns (operator_name, bus_class, note)
    e.g. 'KSRTC FP (Pala, Kottayam)' → ('KSRTC', 'FP', 'Pala, Kottayam')
    """
    raw = raw.strip().rstrip(",").rstrip("*").strip()
    # strip "Last Bus" trailing notes
    raw = re.sub(r"\s*\(?\s*[Ll]ast\s*[Bb]us.*", "", raw).strip()

    note_match = re.search(r"\((.+?)\)\s*$", raw)
    note = note_match.group(1).strip() if note_match else ""
    raw_no_note = raw[:note_match.start()].strip() if note_match else raw

    parts = raw_no_note.split()
    op_name = parts[0].strip(".")
    bus_class = parts[1] if len(parts) > 1 else ""
    return op_name, bus_class, note

def parse_raw_block(text: str) -> list[dict]:
    entries = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = LINE_RE.match(line)
        if not m:
            continue
        time_str, rest = m.group(1).strip(), m.group(2).strip()
        op_name, bus_class, note = clean_operator(rest)
        try:
            t = parse_time(time_str)
        except ValueError:
            continue
        entries.append({
            "time_str": t.strftime("%H:%M"),
            "operator": op_name,
            "bus_class": bus_class,
            "note": note,
        })
    return entries


# ── build trip + stop_times for Route 1 (Nechiphuzhoor known time → backward/forward) ──
def build_route1_trips(raw_text: str, existing_trips: list, base_id: int) -> tuple[list, list]:
    """
    observed stop: Nechiphuzhoor at the given time.
    Full sequence: Koothattukulam → Ramapuram → Nechiphuzhoor → Pala
    """
    entries = parse_raw_block(raw_text)
    trips = []
    stop_times = []
    tid = base_id

    # existing trip ids to avoid clashes
    existing_ids = {t["id"] for t in existing_trips}

    for e in entries:
        nech_time = parse_time(e["time_str"])
        ksrtc = is_ksrtc(e["operator"])
        ramp_to_nech = SEG_R1["ramapuram_to_nechiphuzhoor_ksrtc"] if ksrtc else SEG_R1["ramapuram_to_nechiphuzhoor_priv"]

        # estimate times at each stop
        koot_time  = nech_time - timedelta(minutes=SEG_R1["koothattukulam_to_ramapuram"] + ramp_to_nech)
        ramp_time  = nech_time - timedelta(minutes=ramp_to_nech)
        pala_time  = nech_time + timedelta(minutes=SEG_R1["nechiphuzhoor_to_pala"])

        trip_id = f"trip_{tid:03d}"
        while trip_id in existing_ids:
            tid += 1
            trip_id = f"trip_{tid:03d}"
        existing_ids.add(trip_id)

        trips.append({
            "id": trip_id,
            "route_id": "route_1",
            "operator": e["operator"],
            "bus_class": e["bus_class"] or None,
            "direction": "koothattukulam_to_pala",
            "note": e["note"] or None,
            "observed_stop": "Nechiphuzhoor",
            "data_source": "nechiphuzhoor_timings_block",
        })
        for seq, (stop_id, t, confidence) in enumerate([
            ("stop_koothattukulam", to_hhmm(koot_time), "estimated"),
            ("stop_ramapuram",      to_hhmm(ramp_time), "estimated"),
            ("stop_nechiphuzhoor",   to_hhmm(nech_time), "observed"),
            ("stop_pala",           to_hhmm(pala_time), "estimated"),
        ], start=1):
            stop_times.append({
                "trip_id": trip_id,
                "stop_id": stop_id,
                "stop_sequence": seq,
                "departure_time": t,
                "time_confidence": confidence,
            })
        tid += 1

    return trips, stop_times


# ── build Route 2 Valavoor→Uzhavoor (reverse: Pala→Valavoor→Uzhavoor→Koothattukulam) ──
def build_route2_uzhavoor_direction(raw_text: str, existing_trips: list, base_id: int) -> tuple[list, list]:
    """
    observed stop: Valavoor at the given time, direction towards Uzhavoor/Koothattukulam.
    Full sequence: Pala → Valavoor → Uzhavoor → Koothattukulam
    """
    entries = parse_raw_block(raw_text)
    trips = []
    stop_times = []
    tid = base_id
    existing_ids = {t["id"] for t in existing_trips}

    for e in entries:
        val_time  = parse_time(e["time_str"])
        pala_time = val_time - timedelta(minutes=SEG_R2["pala_to_valavoor"])
        uzh_time  = val_time + timedelta(minutes=SEG_R2["valavoor_to_uzhavoor"])
        koot_time = uzh_time + timedelta(minutes=SEG_R2["uzhavoor_to_koothattukulam"])

        trip_id = f"trip_{tid:03d}"
        while trip_id in existing_ids:
            tid += 1
            trip_id = f"trip_{tid:03d}"
        existing_ids.add(trip_id)

        trips.append({
            "id": trip_id,
            "route_id": "route_2",
            "operator": e["operator"],
            "bus_class": e["bus_class"] or None,
            "direction": "pala_to_koothattukulam",
            "note": e["note"] or None,
            "observed_stop": "Valavoor",
            "data_source": "valavoor_to_uzhavoor_timings_block",
        })
        for seq, (stop_id, t, confidence) in enumerate([
            ("stop_pala",            to_hhmm(pala_time), "estimated"),
            ("stop_valavoor",        to_hhmm(val_time),  "observed"),
            ("stop_uzhavoor",        to_hhmm(uzh_time),  "estimated"),
            ("stop_koothattukulam",  to_hhmm(koot_time), "estimated"),
        ], start=1):
            stop_times.append({
                "trip_id": trip_id,
                "stop_id": stop_id,
                "stop_sequence": seq,
                "departure_time": t,
                "time_confidence": confidence,
            })
        tid += 1

    return trips, stop_times


# ── build Route 2 Valavoor→Pala ───────────────────────────────────────────────
def build_route2_pala_direction(raw_text: str, existing_trips: list, base_id: int) -> tuple[list, list]:
    """
    observed stop: Valavoor at the given time, direction towards Pala.
    Full sequence: Koothattukulam → Uzhavoor → Valavoor → Pala
    """
    entries = parse_raw_block(raw_text)
    trips = []
    stop_times = []
    tid = base_id
    existing_ids = {t["id"] for t in existing_trips}

    for e in entries:
        val_time  = parse_time(e["time_str"])
        uzh_time  = val_time - timedelta(minutes=SEG_R2["uzhavoor_to_valavoor"])
        koot_time = uzh_time - timedelta(minutes=SEG_R2["koothattukulam_to_uzhavoor"])
        pala_time = val_time + timedelta(minutes=SEG_R2["valavoor_to_pala"])

        trip_id = f"trip_{tid:03d}"
        while trip_id in existing_ids:
            tid += 1
            trip_id = f"trip_{tid:03d}"
        existing_ids.add(trip_id)

        trips.append({
            "id": trip_id,
            "route_id": "route_2",
            "operator": e["operator"],
            "bus_class": e["bus_class"] or None,
            "direction": "koothattukulam_to_pala",
            "note": e["note"] or None,
            "observed_stop": "Valavoor",
            "data_source": "valavoor_to_pala_timings_block",
        })
        for seq, (stop_id, t, confidence) in enumerate([
            ("stop_koothattukulam",  to_hhmm(koot_time), "estimated"),
            ("stop_uzhavoor",        to_hhmm(uzh_time),  "estimated"),
            ("stop_valavoor",        to_hhmm(val_time),  "observed"),
            ("stop_pala",            to_hhmm(pala_time), "estimated"),
        ], start=1):
            stop_times.append({
                "trip_id": trip_id,
                "stop_id": stop_id,
                "stop_sequence": seq,
                "departure_time": t,
                "time_confidence": confidence,
            })
        tid += 1

    return trips, stop_times


# ── load existing JSON, append, save ─────────────────────────────────────────
JSON_PATH = os.path.join(os.path.dirname(__file__), "gtfs_buses.json")

with open(JSON_PATH, "r", encoding="utf-8-sig") as f:
    data = json.load(f)

existing_trips    = data.get("trips", [])
existing_st       = data.get("stop_times", [])
existing_routes   = data.get("routes", [])

# Find highest existing trip number to avoid collisions
existing_nums = []
for t in existing_trips:
    m = re.search(r"(\d+)$", t["id"])
    if m:
        existing_nums.append(int(m.group(1)))
next_id = (max(existing_nums) + 1) if existing_nums else 1

print(f"Existing trips: {len(existing_trips)}, next trip ID base: {next_id}")

# Build new trips
t1, st1 = build_route1_trips(NECHIPUZHOOR_TO_PALA_RAW,   existing_trips, next_id)
next_id += len(t1)
t2, st2 = build_route2_uzhavoor_direction(VALAVOOR_TO_UZHAVOOR_RAW, existing_trips + t1, next_id)
next_id += len(t2)
t3, st3 = build_route2_pala_direction(VALAVOOR_TO_PALA_RAW, existing_trips + t1 + t2, next_id)

print(f"New Route-1 (Nechiphuzhoor->Pala) trips: {len(t1)}")
print(f"New Route-2 (Valavoor->Uzhavoor) trips: {len(t2)}")
print(f"New Route-2 (Valavoor->Pala)    trips: {len(t3)}")
print(f"Total new stop_times: {len(st1)+len(st2)+len(st3)}")

# Append to JSON
data["trips"]      = existing_trips + t1 + t2 + t3
data["stop_times"] = existing_st    + st1 + st2 + st3

with open(JSON_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"\nWritten to {JSON_PATH}")
print(f"Total trips now:      {len(data['trips'])}")
print(f"Total stop_times now: {len(data['stop_times'])}")
