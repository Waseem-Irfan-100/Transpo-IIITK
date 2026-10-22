"""Apply the 2026-10-21 handwritten-note corrections to transpo2.db.  usage: apply_changes.py DB [--commit]"""
import re
import sqlite3
import sys

DB, COMMIT = sys.argv[1], "--commit" in sys.argv
c = sqlite3.connect(DB)
c.execute("PRAGMA foreign_keys=ON")
log = []  # (feedback row, action, trip, before, after)


def key(n):
    return re.sub(r"[^a-z0-9]+", " ", n.lower()).strip()


def sid(name):
    r = c.execute("select id from stops where name=?", (name,)).fetchone()
    if not r:
        raise SystemExit(f"unknown stop {name}")
    return r[0]


def path(tid):
    return " > ".join(f"{n} {t}" for n, t in c.execute(
        "select s.name, st.time from stop_times st join stops s on s.id=st.stop_id where trip_id=? order by seq", (tid,)))


def info(tid):
    r = c.execute("select operator,bus_class from trips where id=?", (tid,)).fetchone()
    return f"{r[0]} {r[1]} | {path(tid)}" if r else ""


def hm(m):
    return "%02d:%02d" % divmod(m % 1440, 60)


def mins(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def build(anchor_stop, anchor_time, stops_gaps):
    """stops_gaps: [(stop, gap_from_prev)], first gap ignored. Times are counted out from the anchor stop."""
    names = [s for s, _ in stops_gaps]
    i = names.index(anchor_stop)
    t = [None] * len(names)
    t[i] = mins(anchor_time)
    for j in range(i + 1, len(names)):
        t[j] = t[j - 1] + stops_gaps[j][1]
    for j in range(i - 1, -1, -1):
        t[j] = t[j + 1] - stops_gaps[j + 1][1]
    return [(n, hm(x)) for n, x in zip(names, t)]


def set_stops(tid, rows, observed):
    c.execute("delete from stop_times where trip_id=?", (tid,))
    for seq, (n, t) in enumerate(rows, 1):
        c.execute("insert into stop_times(trip_id,seq,stop_id,time,confidence) values(?,?,?,?,?)",
                  (tid, seq, sid(n), t, "observed" if n in observed else "estimated"))


def delete(row, tid, why):
    before = info(tid)
    assert before, tid
    c.execute("delete from stop_times where trip_id=?", (tid,))
    c.execute("delete from trips where id=?", (tid,))
    log.append((row, "DELETE", tid, before, "", why))


def modify(row, tid, rows, observed, why, operator=None, bus_class=None, route_id=None, origin_confirmed=None):
    before = info(tid)
    assert before, tid
    if operator:
        c.execute("update trips set operator=? where id=?", (operator, tid))
    if bus_class:
        c.execute("update trips set bus_class=? where id=?", (bus_class, tid))
    if route_id is not None:
        c.execute("update trips set route_id=? where id=?", (route_id, tid))
    if origin_confirmed is not None:
        c.execute("update trips set origin_confirmed=? where id=?", (int(origin_confirmed), tid))
    set_stops(tid, rows, observed)
    log.append((row, "UPDATE", tid, before, info(tid), why))


next_id = [c.execute("select max(cast(substr(id,6) as int)) from trips where id glob 'trip_[0-9]*'").fetchone()[0]]


def add(row, operator, bus_class, rows, observed, why, route_id=None, origin_confirmed=True):
    next_id[0] += 1
    tid = f"trip_{next_id[0]}"
    c.execute("insert into trips(id,route_id,operator,bus_class,runs_weekends,source_note,origin_confirmed) "
              "values(?,?,?,?,1,'Manual_Trips',?)", (tid, route_id, operator, bus_class, int(origin_confirmed)))
    set_stops(tid, rows, observed)
    log.append((row, "ADD", tid, "", info(tid), why))
    return tid


# ── new stops (+ search aliases) ────────────────────────────────────────────
NEW_STOPS = {  # name: (lat, lon, aliases)
    "Thodupuzha": (9.8959, 76.7184, ["thoduphuzha", "thodupuzha"]),
    "Adimali": (10.0108, 76.9536, ["adimaly", "adimali"]),
    "Mankulam": (None, None, ["mankulam", "mamkulam"]),
    "Anakkulam": (None, None, ["anakkulam", "aanakkulam"]),
}
for name, (lat, lon, al) in NEW_STOPS.items():
    if not c.execute("select 1 from stops where name=?", (name,)).fetchone():
        c.execute("insert into stops(name,lat,lon,coord_source) values(?,?,?,?)",
                  (name, lat, lon, "approx. town centre, added 2026-10-21 - verify" if lat else None))
        log.append(("-", "ADD STOP", name, "", f"lat={lat} lon={lon}", "needed by new Thodupuzha / Shajees trips"))
    s = sid(name)
    for a in set(al + [key(name)]):
        c.execute("insert or ignore into stop_aliases(alias,stop_id) values(?,?)", (key(a), s))

# ── gaps (minutes) ──────────────────────────────────────────────────────────
PVT = [("Pala", 0), ("Nechiphuzhoor", 15), ("Ramapuram", 15), ("Koothattukulam", 30), ("Piravom", 20)]
KSR = [("Pala", 0), ("Nechiphuzhoor", 15), ("Ramapuram", 10), ("Koothattukulam", 25), ("Piravom", 20)]
TDP = [("Pala", 0), ("Nechiphuzhoor", 15), ("Ramapuram", 15), ("Thodupuzha", 30)]
N = {"Nechiphuzhoor"}


def upto(pattern, last):
    names = [s for s, _ in pattern]
    return pattern[:names.index(last) + 1]


# ── new route maps ──────────────────────────────────────────────────────────
def add_route(code, name, direction, pattern):
    r = c.execute("select id from routes where code=?", (code,)).fetchone()
    if r:
        return r[0]
    rid = c.execute("insert into routes(code,name,direction) values(?,?,?)", (code, name, direction)).lastrowid
    prev = None
    for seq, (s, gap) in enumerate(pattern, 1):
        c.execute("insert into route_stops(route_id,seq,stop_id,offset_min_from_prev) values(?,?,?,?)",
                  (rid, seq, sid(s), None if seq == 1 else gap))
    log.append(("-", "ADD ROUTE", code, "", name + " | " + " > ".join(f"{s}(+{g})" for s, g in pattern[1:]), ""))
    return rid


R_TDP = add_route("PTDP", "Pala - Nechiphuzhoor - Ramapuram - Thodupuzha", "Pala->Thodupuzha", TDP)
SHAJEE = [("Pala", 0), ("Valavoor", 15), ("Uzhavoor", 10), ("Koothattukulam", 25), ("Thodupuzha", 60),
          ("Adimali", 135), ("Mankulam", 75), ("Anakkulam", 15)]
R_SHJ = add_route("PANK", "Pala - Valavoor - Uzhavoor - Koothattukulam - Thodupuzha - Adimali - Mankulam - Anakkulam",
                  "Pala->Anakkulam", SHAJEE)

# ════ Image 1: Nechiphuzhoor -> Pala (Nechiphuzhoor times) ══════════════════
bk = sqlite3.connect(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
# row 1: trip_005 ends at Pala (server copy still has it in full; local copy had it deleted earlier)
if c.execute("select 1 from trips where id='trip_005'").fetchone():
    c.execute("delete from stop_times where trip_id='trip_005' and seq>4")
    log.append((1, "UPDATE", "trip_005", "", info("trip_005"), "Mundakkayam part removed - ends at Pala"))
else:
    t = bk.execute("select id,route_id,operator,bus_class,runs_weekends,source_note,origin_confirmed from trips where id='trip_005'").fetchone()
    c.execute("insert into trips(id,route_id,operator,bus_class,runs_weekends,source_note,origin_confirmed) values(?,?,?,?,?,?,?)", t)
    for row in bk.execute("select trip_id,seq,stop_id,time,confidence from stop_times where trip_id='trip_005' and seq<=4 order by seq"):
        c.execute("insert into stop_times(trip_id,seq,stop_id,time,confidence) values(?,?,?,?,?)", row)
    log.append((1, "RESTORE", "trip_005", "(deleted earlier today)", info("trip_005"), "restored, Mundakkayam part removed - ends at Pala"))
# row 2: 09:40 KSRTC ends at Pala (no Kottayam)
modify(2, "trip_028", [("Koothattukulam", "09:00"), ("Ramapuram", "09:30"), ("Nechiphuzhoor", "09:40"), ("Pala", "09:55")], N,
       "ends at Pala - Ettumanoor/Kottayam removed")
# row 3: 09:42 KSRTC ends at Kumily
rows = [(n, t) for n, t in c.execute("select s.name, st.time from stop_times st join stops s on s.id=st.stop_id where trip_id='trip_029' order by seq")]
rows = rows[:[n for n, _ in rows].index("Kumily") + 1]
modify(3, "trip_029", rows, N, "ends at Kumily - Chottanikara/Vettikkal/Piravom/Anchalpetty removed")
# row 4: 13:27 is KSRTC, not St Rocky's
modify(4, "trip_052", [("Koothattukulam", "12:47"), ("Ramapuram", "13:17"), ("Nechiphuzhoor", "13:27"), ("Pala", "13:42")], N,
       "operator St Rocky's -> KSRTC (LS)", operator="KSRTC", bus_class="LS")
# row 5: 20:40 KSRTC to Ranni (was 20:45, ended at Pala)
modify(5, "trip_093", [("Koothattukulam", "20:00"), ("Ramapuram", "20:30"), ("Nechiphuzhoor", "20:40"), ("Pala", "20:55"),
                       ("Ponkunnam", "21:15"), ("Kanjirappally", "21:25"), ("Erumely", "21:50"), ("Ranny", "22:10")], N,
       "Nechiphuzhoor 20:45 -> 20:40, extended Pala -> Ranny (gaps from trip_078)")

# ════ Image 1: Pala -> Nechiphuzhoor ═══════════════════════════════════════
delete(6, "trip_1000", "no bus at 06:15 (Pala)")
add(7, "KSRTC", "LS", build("Nechiphuzhoor", "06:40", upto(KSR, "Ramapuram")), N, "new: Nechiphuzhoor 06:40, Pala -> Ramapuram")
add(8, "Sivaparvathy", "Private", build("Nechiphuzhoor", "06:50", PVT), N, "new: Nechiphuzhoor 06:50, Pala -> Piravom")
add(9, "St Rocky's", "Private", build("Nechiphuzhoor", "07:10", upto(PVT, "Koothattukulam")), N, "new: Nechiphuzhoor 07:10, Pala -> Koothattukulam")
delete(10, "trip_1006", "owner: remove the St Rocky's around 09:10 (Pala 09:00 / Nechiphuzhoor 09:15)")
add(11, "Devamatha", "Private", build("Nechiphuzhoor", "10:22", upto(PVT, "Koothattukulam")), N, "new: Nechiphuzhoor 10:22, Pala -> Koothattukulam")
add(12, "St Thomas", "Private", build("Nechiphuzhoor", "10:32", upto(PVT, "Ramapuram")), N, "new: Nechiphuzhoor 10:32, Pala -> Ramapuram (as on paper)")
modify(13, "trip_1015", build("Nechiphuzhoor", "11:22", PVT), N, "St Rocky's Pala 11:25 -> Sivaparvathy, Nechiphuzhoor 11:22, to Piravom",
       operator="Sivaparvathy", origin_confirmed=True)
delete(13, "trip_1014", "owner: no St Rocky's at Nechiphuzhoor 11:25 either - Sivaparvathy 11:22 runs instead")
add(14, "Allons", "Private", build("Nechiphuzhoor", "11:30", TDP), N, "new: Nechiphuzhoor 11:30, Pala -> Ramapuram -> Thodupuzha", route_id=R_TDP)
add(15, "Devamatha", "Private", build("Nechiphuzhoor", "13:15", upto(PVT, "Koothattukulam")), N, "new: Nechiphuzhoor 13:15, Pala -> Koothattukulam")
add(16, "St Thomas", "Private", build("Nechiphuzhoor", "14:30", upto(PVT, "Ramapuram")), N, "new: Nechiphuzhoor 14:30, Pala -> Ramapuram")
modify(17, "trip_1030", build("Nechiphuzhoor", "15:30", PVT), N, "St Rocky's Pala 15:30 -> Sivaparvathy, Nechiphuzhoor 15:30, to Piravom",
       operator="Sivaparvathy", origin_confirmed=True)
delete(17, "trip_1029", "owner: no St Rocky's at Nechiphuzhoor 15:30 - Sivaparvathy runs instead")
modify(18, "trip_1031", build("Nechiphuzhoor", "15:45", TDP), N, "St Rocky's Pala 15:45 -> Allons, Nechiphuzhoor 15:45, to Thodupuzha",
       operator="Allons", route_id=R_TDP, origin_confirmed=True)
add(19, "KSRTC", "LS", build("Nechiphuzhoor", "17:45", upto(KSR, "Ramapuram")), N, "new: Nechiphuzhoor 17:45, Pala -> Ramapuram")
# row 20: 18:25 KSRTC goes to Kannur (no Erumely); rebuild in route order
modify(20, "trip_182", [
    ("Kanjirappally", "17:15"), ("Erattupetta", "18:00"), ("Bharananganam", "18:10"), ("Pala", "18:25"), ("Nechiphuzhoor", "18:40"),
    ("Ramapuram", "18:50"), ("Koothattukulam", "19:15"), ("Piravom", "19:35"), ("Thrippunithura", "20:05"), ("Vyttila", "20:25"),
    ("Ernakulam", "20:30"), ("Aluva", "21:20"), ("Angamaly", "21:45"), ("Chalakudy", "22:10"), ("Puthukkad", "22:40"),
    ("Thrissur", "23:00"), ("Kunnamkulam", "23:45"), ("Changaramkulam", "00:05"), ("Edappal", "00:20"), ("Kuttipuram", "00:35"),
    ("Valanchery", "00:45"), ("Kottakkal", "01:05"), ("Kozhikode University", "01:40"), ("Kozhikode", "02:10"),
    ("Koyilandy", "03:00"), ("Vadakara", "03:40"), ("Thalassery", "04:20"), ("Kannur", "04:50")], N,
       "ends at Kannur (Thalassery +30m); Erumely and the Iritty/Payyavoor/Chandanakampara branch removed; stops put back in route order")
modify(21, "trip_1040", build("Nechiphuzhoor", "19:00", upto(PVT, "Ramapuram")), N, "St Rocky's Pala 19:00 -> Devamatha, Nechiphuzhoor 19:00, to Ramapuram",
       operator="Devamatha", origin_confirmed=True)
add(22, "KSRTC", "LS", build("Pala", "19:30", upto(KSR, "Koothattukulam")), {"Pala"}, "new: Pala 19:30 -> Koothattukulam")
delete(23, "trip_1042", "no St Rocky's at 20:00 (Pala)")
add(24, "St Thomas", "Private", build("Pala", "20:15", upto(PVT, "Ramapuram")), {"Pala"}, "new: Pala 20:15 -> Ramapuram")

# ════ Image 2: Valavoor <-> Pala ═══════════════════════════════════════════
add(25, "Christuraj", "Private", [("Uzhavoor", "09:25"), ("Valavoor", "09:35"), ("Pala", "09:50")], {"Valavoor"},
    "new: Valavoor 09:35, Uzhavoor -> Pala")
add(26, "Shajees", "Private", [("Anakkulam", "08:40"), ("Mankulam", "08:55"), ("Adimali", "10:15"), ("Thodupuzha", "12:50"),
                               ("Koothattukulam", "13:30"), ("Uzhavoor", "13:55"), ("Valavoor", "14:05"), ("Pala", "14:20")],
    {"Anakkulam", "Mankulam", "Adimali", "Thodupuzha", "Koothattukulam", "Valavoor", "Pala"},
    "new: Shajee Motors Anakkulam -> Pala (poster times; Valavoor 14:05 from note; Uzhavoor estimated)", route_id=R_SHJ)
delete(27, "trip_352", "duplicate KSRTC Valavoor 17:05 coming from Koothattukulam (trip_127 kept)")
for tid in ("trip_311", "trip_312", "trip_313"):
    delete(28, tid, "no 05:10 / 05:15 / 05:35 private bus from Pala")
delete(28, "trip_314", "St Mary 05:55 runs only in the evening (17:55 trip_381 kept)")
modify(29, "trip_273", build("Pala", "05:55", [("Pala", 0), ("Valavoor", 15), ("Uzhavoor", 10), ("Koothattukulam", 30),
                                               ("Muvattupuzha", 20), ("Perumbavoor", 25), ("Angamaly", 30), ("Chalakudy", 20),
                                               ("Thrissur", 85)]), {"Valavoor"},
       "goes to Thrissur via Koothattukulam - Muvattupuzha (Route 2 + Route 1 gaps), not Ernakulam")
delete(30, "trip_316", "no Christuraj at 06:30 (Pala)")
delete(31, "trip_317", "06:45 runs only in the evening (18:45 trip_384 kept)")
delete(31, "trip_318", "07:05 runs only in the evening (19:05 trip_385 kept)")
add(32, "Shajees", "Private", [("Pala", "15:40"), ("Valavoor", "15:55"), ("Uzhavoor", "16:05"), ("Koothattukulam", "16:30"),
                               ("Thodupuzha", "17:30"), ("Adimali", "19:45"), ("Mankulam", "21:00"), ("Anakkulam", "21:15")],
    {"Pala", "Koothattukulam", "Thodupuzha", "Adimali", "Mankulam", "Anakkulam"},
    "new: Shajee Motors Pala 15:40 -> Anakkulam (poster times; Valavoor/Uzhavoor estimated)", route_id=R_SHJ)

for r in log:
    print(r[0], r[1], r[2], "\n   before:", r[3], "\n   after: ", r[4], "\n   why:   ", r[5])
print("trips now:", c.execute("select count(*) from trips").fetchone()[0])
if COMMIT:
    c.commit()
    print("COMMITTED")
else:
    c.rollback()
    print("dry run - rolled back")

import json
json.dump(log, open(sys.argv[0].replace(".py", "_log.json"), "w"), indent=1)
