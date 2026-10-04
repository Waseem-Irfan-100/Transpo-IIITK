"""Regenerates every Excel sheet from the database so the workbook can never disagree with the API.

Sheets: Summary, Stops, Routes, Trips, Stop_Times, Trips_Full (Readable), Route Maps & Patterns, New_Trips,
trip_fares, Needs_Input (quarantined trips / rows still waiting for your decision - nothing is lost).
"""
from __future__ import annotations

import csv
import os
import re
from collections import Counter
from datetime import datetime
from typing import Dict, List, Optional

import openpyxl
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from sqlalchemy.orm import Session

from ..domain.models import Fare, Route, Stop, StopTime, Trip

NEW_SOURCES = ("New_Trips", "Manual_Trips")


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def trip_sort_key(tid: str):
    m = re.search(r"(\d+)$", tid)
    return (int(m.group(1)) if m else 10 ** 9, tid)


def _sheet(wb, title: str, header: List[str], rows):
    ws = wb.create_sheet(title)
    ws.append(header)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="891F0E")
    for r in rows:
        ws.append(list(r))
    for i, h in enumerate(header, 1):
        width = max([len(str(h))] + [len(str(r[i - 1])) for r in ws.iter_rows(min_row=2, values_only=True)][:300]) + 2
        ws.column_dimensions[get_column_letter(i)].width = min(width, 70)
    ws.freeze_panes = "A2"
    return ws


class ExcelExporter:
    def __init__(self, needs_input_csv: Optional[str] = None):
        self.needs_input_csv = needs_input_csv

    def export(self, db: Session, out_path: str) -> Dict[str, int]:
        stops: List[Stop] = db.query(Stop).order_by(Stop.name).all()
        by_id = {s.id: s for s in stops}
        routes: List[Route] = db.query(Route).order_by(Route.id).all()
        route_code = {r.id: r.code for r in routes}
        trips: List[Trip] = sorted(db.query(Trip).all(), key=lambda t: trip_sort_key(t.id))
        times: Dict[str, List[StopTime]] = {}
        for st in db.query(StopTime).order_by(StopTime.trip_id, StopTime.seq):
            times.setdefault(st.trip_id, []).append(st)
        fares: List[Fare] = db.query(Fare).all()

        wb = openpyxl.Workbook()
        wb.remove(wb.active)

        def first_last(t):
            rows = times[t.id]
            return by_id[rows[0].stop_id].name, by_id[rows[-1].stop_id].name

        def direction(t):
            a, b = first_last(t)
            return f"{slug(a)}_to_{slug(b)}"

        # Summary ----------------------------------------------------------
        ops = Counter(t.operator for t in trips)
        rcount = Counter(route_code.get(t.route_id) or "(none)" for t in trips)
        rows = [("Generated: " + datetime.now().strftime("%d %b %Y, %I:%M %p") + "  (from the database)", None), (None, None),
                ("CATEGORY", "COUNT"), ("Total Stops", len(stops)), ("Total Routes", len(routes)),
                ("Total Trips", len(trips)), ("Total Stop-Times", sum(len(v) for v in times.values())),
                ("Total Fares", len(fares)), (None, None), ("OPERATOR", "TRIPS")]
        rows += [(k, v) for k, v in ops.most_common()] + [(None, None), ("ROUTE", "TRIPS")] + \
                [(k, v) for k, v in sorted(rcount.items())]
        ws = wb.create_sheet("Summary")
        ws.append(["TRANSPO Database Export", None])
        for r in rows:
            ws.append(list(r))
        ws.column_dimensions["A"].width = 60

        # Stops ---------------------------------------------------------------
        _sheet(wb, "Stops", ["Stop ID", "Name", "Short Name", "Latitude", "Longitude", "Coordinate Source"],
               [(slug(s.name), s.name, s.name, s.lat, s.lon, s.coord_source) for s in stops])

        # Routes --------------------------------------------------------------
        def rr(r):
            names = [by_id[rs.stop_id].name for rs in r.stops]
            return (r.code, r.code, r.name, r.direction, names[0], names[-1], rcount.get(r.code, 0))
        _sheet(wb, "Routes", ["Route ID", "Route Number", "Name", "Description", "Start Stop", "End Stop", "Total Trips"],
               [rr(r) for r in routes])

        # Trips ---------------------------------------------------------------
        def trip_row(t):
            a, b = first_last(t)
            obs = next((by_id[x.stop_id].name for x in times[t.id] if x.confidence == "observed"), None)
            note = "" if t.origin_confirmed else "earlier stops estimated from the observed stop; bus may start further away"
            return (t.id, route_code.get(t.route_id), t.operator, t.bus_class, direction(t), a, b, note, obs,
                    t.source_note, t.runs_weekends)
        _sheet(wb, "Trips", ["Trip ID", "Route ID", "Operator", "Bus Class", "Direction", "Origin", "Destination",
                             "Note", "Observed Stop", "Data Source", "Runs Weekends"], [trip_row(t) for t in trips])

        # Stop_Times ------------------------------------------------------------
        _sheet(wb, "Stop_Times", ["Trip ID", "Stop ID", "Stop Name", "Sequence", "Departure Time", "Time Confidence"],
               [(st.trip_id, slug(by_id[st.stop_id].name), by_id[st.stop_id].name, st.seq, st.time, st.confidence)
                for t in trips for st in times[t.id]])

        # Trips_Full (Readable) / New_Trips -----------------------------------
        def readable(t):
            return [(t.id, route_code.get(t.route_id), t.operator, t.bus_class, direction(t),
                     by_id[st.stop_id].name, st.time, st.confidence, "", t.runs_weekends) for st in times[t.id]]
        head = ["Trip ID", "Route", "Operator", "Class", "Direction", "Stop", "Arrival Time", "Confidence", "Note",
                "Runs Weekends"]
        _sheet(wb, "Trips_Full (Readable)", head,
               [r for t in trips if t.source_note not in NEW_SOURCES for r in readable(t)])

        # Route Maps & Patterns -------------------------------------------------
        def pattern_text(r):
            parts = []
            for i, rs in enumerate(r.stops):
                parts.append(by_id[rs.stop_id].name)
                if i + 1 < len(r.stops):
                    gap = r.stops[i + 1].offset_min_from_prev
                    parts.append(f"(+{gap}m)" if gap is not None else "(gap not defined)")
            return " \u2794 ".join(parts)
        _sheet(wb, "Route Maps & Patterns", ["Route Description", "Stop Sequence & Time Gaps (Minutes)"],
               [(r.name, pattern_text(r)) for r in routes])

        _sheet(wb, "New_Trips", head, [r for t in trips if t.source_note in NEW_SOURCES for r in readable(t)])

        # trip_fares ------------------------------------------------------------
        _sheet(wb, "trip_fares", ["from_stop", "to_stop", "bus_class", "amount"],
               [(by_id[f.from_stop_id].name, by_id[f.to_stop_id].name, f.bus_class, f.amount) for f in fares])

        # Needs_Input -----------------------------------------------------------
        ni = []
        if self.needs_input_csv and os.path.exists(self.needs_input_csv):
            with open(self.needs_input_csv, newline="", encoding="utf-8") as f:
                ni = [list(r.values()) for r in csv.DictReader(f)]
        _sheet(wb, "Needs_Input", ["kind", "trip_id", "operator", "problem", "detail", "rows (stop@time)"], ni)

        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        wb.save(out_path)
        return {"stops": len(stops), "routes": len(routes), "trips": len(trips),
                "stop_times": sum(len(v) for v in times.values()), "fares": len(fares), "needs_input": len(ni)}
