"""
export_to_excel.py
Exports gtfs_buses.json into a single Excel workbook with multiple sheets:
  1. Summary      - quick stats overview
  2. Stops        - all 50 stops with lat/lon
  3. Routes       - all 12 routes
  4. Trips        - all 361 trips
  5. Stop_Times   - all 1282 stop_times
  6. Trips_Full   - denormalized view (trip + stop + time in one row, human readable)
"""
import json, os
from collections import Counter
from datetime import datetime
import openpyxl
from openpyxl.styles import (PatternFill, Font, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter

# ── paths ─────────────────────────────────────────────────────────────────────
BASE    = os.path.dirname(os.path.abspath(__file__))
JSON    = os.path.join(BASE, "data", "gtfs_buses.json")
OUT     = os.path.join(BASE, "data", "db_export", "transpo_database.xlsx")

with open(JSON, "r", encoding="utf-8-sig") as f:
    data = json.load(f)

stops       = data.get("stops", [])
routes      = data.get("routes", [])
trips       = data.get("trips", [])
stop_times  = data.get("stop_times", [])

# ── quick lookup maps ─────────────────────────────────────────────────────────
stop_name = {s["id"]: s["name"] for s in stops}
trip_map  = {t["id"]: t for t in trips}

# ── style helpers ─────────────────────────────────────────────────────────────
HEADER_FILL  = PatternFill("solid", fgColor="1E3A5F")   # dark navy
ALT_FILL     = PatternFill("solid", fgColor="EAF2FF")   # light blue
WHITE_FILL   = PatternFill("solid", fgColor="FFFFFF")
HEADER_FONT  = Font(bold=True, color="FFFFFF", name="Calibri", size=11)
BODY_FONT    = Font(name="Calibri", size=10)
BOLD_FONT    = Font(bold=True, name="Calibri", size=10)
CENTER       = Alignment(horizontal="center", vertical="center")
LEFT         = Alignment(horizontal="left",   vertical="center")
THIN         = Side(style="thin", color="CCCCCC")
BORDER       = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

FILLS = {
    "route_1": PatternFill("solid", fgColor="D6E4FF"),
    "route_2": PatternFill("solid", fgColor="D6F5E4"),
    "route_3": PatternFill("solid", fgColor="FFF3CD"),
    "route_4": PatternFill("solid", fgColor="F8D7DA"),
}

def style_header(ws, row=1, col_count=None, height=28):
    ws.row_dimensions[row].height = height
    for col in range(1, (col_count or ws.max_column) + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill   = HEADER_FILL
        cell.font   = HEADER_FONT
        cell.alignment = CENTER
        cell.border = BORDER

def style_body(ws, start_row=2, alt=True):
    for i, row in enumerate(ws.iter_rows(min_row=start_row, max_row=ws.max_row)):
        fill = ALT_FILL if (alt and i % 2 == 0) else WHITE_FILL
        for cell in row:
            cell.font      = BODY_FONT
            cell.alignment = LEFT
            cell.border    = BORDER
            if cell.fill.fgColor.rgb in ("00000000", "FFFFFFFF", "FF000000"):
                cell.fill = fill

def auto_width(ws, min_w=10, max_w=45):
    for col in ws.columns:
        w = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(w + 3, min_w), max_w)

def freeze(ws, cell="B2"):
    ws.freeze_panes = cell

# ── workbook ──────────────────────────────────────────────────────────────────
wb = openpyxl.Workbook()
wb.remove(wb.active)  # remove default sheet

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1: Summary
# ═══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("Summary")
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 30
ws.column_dimensions["B"].width = 20
ws.column_dimensions["C"].width = 10

title_fill = PatternFill("solid", fgColor="1E3A5F")
title_font = Font(bold=True, color="FFFFFF", name="Calibri", size=14)

ws["A1"] = "TRANSPO Database Export"
ws["A1"].font   = Font(bold=True, color="1E3A5F", name="Calibri", size=16)
ws["A2"] = f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
ws["A2"].font   = Font(italic=True, color="888888", name="Calibri", size=10)
ws.row_dimensions[1].height = 30

# Stats block
stats = [
    ("", ""),
    ("CATEGORY", "COUNT"),
    ("Total Stops",      len(stops)),
    ("Total Routes",     len(routes)),
    ("Total Trips",      len(trips)),
    ("Total Stop-Times", len(stop_times)),
]
for i, (k, v) in enumerate(stats, start=3):
    ws[f"A{i}"] = k
    ws[f"B{i}"] = v
    if k == "CATEGORY":
        ws[f"A{i}"].fill = HEADER_FILL; ws[f"A{i}"].font = HEADER_FONT
        ws[f"B{i}"].fill = HEADER_FILL; ws[f"B{i}"].font = HEADER_FONT
    elif k:
        ws[f"A{i}"].font = BOLD_FONT
        ws[f"B{i}"].font = BODY_FONT

# Operator breakdown
row = 10
ws[f"A{row}"] = "OPERATOR"
ws[f"B{row}"] = "TRIPS"
ws[f"A{row}"].fill = HEADER_FILL; ws[f"A{row}"].font = HEADER_FONT
ws[f"B{row}"].fill = HEADER_FILL; ws[f"B{row}"].font = HEADER_FONT
ops = Counter(t.get("operator", "?") for t in trips)
for op, cnt in ops.most_common():
    row += 1
    ws[f"A{row}"] = op
    ws[f"B{row}"] = cnt
    ws[f"A{row}"].font = BODY_FONT
    ws[f"B{row}"].font = BODY_FONT

# Route breakdown
row += 2
ws[f"A{row}"] = "ROUTE"
ws[f"B{row}"] = "TRIPS"
ws[f"A{row}"].fill = HEADER_FILL; ws[f"A{row}"].font = HEADER_FONT
ws[f"B{row}"].fill = HEADER_FILL; ws[f"B{row}"].font = HEADER_FONT
rts = Counter(t.get("route_id", "?") for t in trips)
for rt, cnt in rts.most_common():
    row += 1
    ws[f"A{row}"] = rt
    ws[f"B{row}"] = cnt
    ws[f"A{row}"].font = BODY_FONT
    ws[f"B{row}"].font = BODY_FONT

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2: Stops
# ═══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("Stops")
ws.sheet_view.showGridLines = False
headers = ["Stop ID", "Name", "Latitude", "Longitude"]
ws.append(headers)
for s in stops:
    ws.append([s["id"], s["name"], s.get("lat"), s.get("lon")])
style_header(ws, col_count=len(headers))
style_body(ws)
auto_width(ws)
freeze(ws)

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3: Routes
# ═══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("Routes")
ws.sheet_view.showGridLines = False
headers = ["Route ID", "Name", "Bidirectional", "Stop Sequence (Forward)"]
ws.append(headers)
for r in routes:
    dirs = r.get("directions", {})
    forward_stops = " → ".join(list(dirs.values())[0]) if dirs else ""
    ws.append([r["id"], r["name"], str(r.get("bidirectional", True)), forward_stops])
style_header(ws, col_count=len(headers))
style_body(ws)
auto_width(ws)
freeze(ws)

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 4: Trips
# ═══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("Trips")
ws.sheet_view.showGridLines = False
headers = ["Trip ID", "Route ID", "Operator", "Bus Class", "Direction",
           "Origin", "Destination", "Note", "Observed Stop", "Data Source"]
ws.append(headers)
for t in trips:
    ws.append([
        t.get("id",""),
        t.get("route_id",""),
        t.get("operator",""),
        t.get("bus_class","") or "",
        t.get("direction",""),
        t.get("origin","") or "",
        t.get("destination","") or "",
        t.get("note","") or "",
        t.get("observed_stop","") or "",
        t.get("data_source","") or "",
    ])
style_header(ws, col_count=len(headers))
# Color-code rows by route
for i, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row), start=0):
    route = row[1].value  # Route ID column
    fill  = FILLS.get(route, WHITE_FILL if i % 2 == 0 else ALT_FILL)
    for cell in row:
        cell.font      = BODY_FONT
        cell.alignment = LEFT
        cell.border    = BORDER
        cell.fill      = fill
auto_width(ws)
freeze(ws)

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 5: Stop_Times
# ═══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("Stop_Times")
ws.sheet_view.showGridLines = False
headers = ["Trip ID", "Stop ID", "Stop Name", "Sequence", "Departure Time", "Time Confidence"]
ws.append(headers)
for st in stop_times:
    ws.append([
        st.get("trip_id",""),
        st.get("stop_id",""),
        stop_name.get(st.get("stop_id",""), st.get("stop_id","")),
        st.get("stop_sequence",""),
        st.get("departure_time","") or "",
        st.get("time_confidence","") or "",
    ])
style_header(ws, col_count=len(headers))
style_body(ws)
auto_width(ws)
freeze(ws)

# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 6: Trips_Full (denormalized, most useful for review)
# ═══════════════════════════════════════════════════════════════════════════════
ws = wb.create_sheet("Trips_Full (Readable)")
ws.sheet_view.showGridLines = False
headers = ["Trip ID", "Route", "Operator", "Class", "Direction",
           "Stop", "Arrival Time", "Confidence", "Note"]
ws.append(headers)

# group stop_times by trip
from collections import defaultdict
trip_st_map = defaultdict(list)
for st in stop_times:
    trip_st_map[st["trip_id"]].append(st)

for t in trips:
    tid = t["id"]
    sts = sorted(trip_st_map[tid], key=lambda x: x.get("stop_sequence", 0))
    for st in sts:
        ws.append([
            tid,
            t.get("route_id",""),
            t.get("operator",""),
            t.get("bus_class","") or "",
            t.get("direction",""),
            stop_name.get(st.get("stop_id",""), st.get("stop_id","")),
            st.get("departure_time","") or "",
            st.get("time_confidence","") or "",
            t.get("note","") or "",
        ])

style_header(ws, col_count=len(headers))
# Color-code by route
for i, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row), start=0):
    route = row[1].value
    fill  = FILLS.get(route, WHITE_FILL if i % 2 == 0 else ALT_FILL)
    for cell in row:
        cell.font      = BODY_FONT
        cell.alignment = LEFT
        cell.border    = BORDER
        cell.fill      = fill
auto_width(ws)
freeze(ws)

# ── save ──────────────────────────────────────────────────────────────────────
# --- NEW SHEET: Route Maps and Patterns ---
ws_patterns = wb.create_sheet(title="Route Maps & Patterns")
ws_patterns.append(["Route Description", "Stop Sequence & Time Gaps (Minutes)"])

# Apply styling
from openpyxl.styles import Font, PatternFill, Alignment
for col in range(1, 3):
    ws_patterns.cell(row=1, column=col).font = Font(bold=True, color="FFFFFF")
    ws_patterns.cell(row=1, column=col).fill = PatternFill(start_color="333333", fill_type="solid")
    ws_patterns.cell(row=1, column=col).alignment = Alignment(horizontal="center")
    
patterns = [
    ("Route 1: Pala to Koothattukulam (via Nechiphuzhoor)", "Pala ➔ (+15m) ➔ Nechiphuzhoor ➔ (+10m) ➔ Ramapuram ➔ (+20m) ➔ Koothattukulam"),
    ("Route 1: Pala to Thrissur & Anaikatti (via Nechiphuzhoor)", "Nechiphuzhoor ➔ (+10m) ➔ Ramapuram ➔ (+20m) ➔ Koothattukulam ➔ (+20m) ➔ Muvattupuzha ➔ (+25m) ➔ Perumbavoor ➔ (+30m) ➔ Angamaly ➔ (+20m) ➔ Chalakudy ➔ (+85m) ➔ Thrissur ➔ (+50m) ➔ Vadakkencherry ➔ (+75m) ➔ Palakkad ➔ (+65m) ➔ Mannarkkad ➔ (+55m) ➔ Thavalam ➔ (+35m) ➔ Agali ➔ (+40m) ➔ Anaikatti"),
    ("Route 1: Thrissur to Sultan Bathery", "Thrissur ➔ (+255m / 4h15m) ➔ Kozhikode ➔ (+45m) ➔ Thamarassery ➔ (+20m) ➔ Adivaram ➔ (+35m) ➔ Vythiri ➔ (+20m) ➔ Kalpetta ➔ (+35m) ➔ Sultan Bathery"),
    ("Route 2: Pala to Koothattukulam (via Valavoor, Uzhavoor)", "Pala ➔ (+15m) ➔ Valavoor ➔ (+10m) ➔ Uzhavoor ➔ (+30m) ➔ Koothattukulam"),
    ("Route 2/4: Pala to Ernakulam (via Piravom)", "Pala ➔ (+15m) ➔ Valavoor ➔ (+10m) ➔ Uzhavoor ➔ (+10m) ➔ Monippally ➔ (+10m) ➔ Elanji ➔ (+20m) ➔ Piravom ➔ (+30m) ➔ Thrippunithura ➔ (+20m) ➔ Vyttila ➔ (+5m) ➔ Ernakulam"),
    ("Route 3: Pala to Ernakulam (via Nechiphuzhoor, Koothattukulam)", "Pala ➔ (+15m) ➔ Nechiphuzhoor ➔ (+15m) ➔ Ramapuram ➔ (+20m) ➔ Koothattukulam ➔ (+20m) ➔ Piravom ➔ (+30m) ➔ Thrippunithura ➔ (+20m) ➔ Vyttila ➔ (+5m) ➔ Ernakulam"),
    ("Guruvayoor Extension (from Vyttila)", "Vyttila ➔ (+20m) ➔ Varapuzha ➔ (+25m) ➔ Paravoor North ➔ (+20m) ➔ Kodungallur ➔ (+55m) ➔ Triprayar ➔ (+50m) ➔ Guruvayoor"),
    ("Kozhikode & Kannur Extension (from Vyttila)", "Vyttila ➔ (+360m / 6h) ➔ Kozhikode ➔ (+150m / 2h30m) ➔ Kannur"),
    ("Kattappana Route (from Pala)", "Pala ➔ Bharananganam ➔ (+15m) ➔ Erattupetta ➔ (+25m) ➔ Vagamon ➔ (+90m) ➔ Elappara ➔ (+115m) ➔ Kattappana"),
    ("Vaikom Route (from Valavoor)", "Valavoor ➔ (+10m) ➔ Uzhavoor ➔ (+50m) ➔ Vaikom"),
]

for row_idx, (desc, pattern) in enumerate(patterns, start=2):
    ws_patterns.cell(row=row_idx, column=1, value=desc)
    ws_patterns.cell(row=row_idx, column=2, value=pattern)
    
ws_patterns.column_dimensions['A'].width = 50
ws_patterns.column_dimensions['B'].width = 180

wb.save(OUT)
print(f"Excel written -> {OUT}")
print(f"Sheets: {[ws.title for ws in wb.worksheets]}")
