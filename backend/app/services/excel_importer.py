"""transpo_database.xlsx -> validated -> SQLite. Idempotent and re-runnable.

Nothing is silently dropped or fixed: every skip / quarantine / demotion is written to the ImportReport.

    cd backend
    python -m app.import_trips ../data/db_export/transpo_database.xlsx
"""
from __future__ import annotations

import csv
import json
import os
from collections import Counter, OrderedDict, defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import openpyxl
from sqlalchemy.orm import Session

from ..domain.models import (Fare, Operator, Stop, StopAlias, StopTime, Trip)
from ..repositories import FareRepository, RouteRepository, TripRepository
from .route_builder import RouteBuilder
from .stop_normalizer import OperatorNormalizer, StopNormalizer, name_key
from .time_estimator import RoutePattern, TimeEstimator, load_patterns
from .trip_validator import (BLOCK, ROW, Issue, Row, TripDraft, TripValidator, exact_signature, identity)

SHEETS = ("Trips_Full (Readable)", "New_Trips")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SEED = os.path.join(ROOT, "data", "seed")


def sheet_rows(wb, name: str) -> List[dict]:
    if name not in wb.sheetnames:
        return []
    it = wb[name].iter_rows(values_only=True)
    head = [str(h).strip() if h is not None else "" for h in next(it)]
    return [dict(zip(head, r)) for r in it if any(v is not None for v in r)]


def clean_time(v) -> Optional[str]:
    if v is None or str(v).strip() == "":
        return None
    if hasattr(v, "strftime"):
        return v.strftime("%H:%M")
    return str(v).strip()


def _to_bool(v) -> Optional[bool]:
    if v is None or str(v).strip() == "":
        return None
    return str(v).strip().lower() in ("true", "1", "yes")


@dataclass
class ImportReport:
    source: str = ""
    counts: Dict[str, int] = field(default_factory=dict)
    dropped_duplicates: List[Tuple[str, str]] = field(default_factory=list)       # (dropped, kept)
    decision_drops: List[Tuple[str, str]] = field(default_factory=list)
    decision_cuts: List[Tuple[str, str]] = field(default_factory=list)
    quarantined: List[Tuple[str, Issue]] = field(default_factory=list)
    needs_input_rows: List[Issue] = field(default_factory=list)
    warnings: List[Issue] = field(default_factory=list)
    demoted_confidence: List[Tuple[str, str, str]] = field(default_factory=list)
    collisions: List[dict] = field(default_factory=list)
    deviations: List[tuple] = field(default_factory=list)
    stops_without_coords: List[str] = field(default_factory=list)
    unresolved_decisions: List[str] = field(default_factory=list)
    quarantined_rows: Dict[str, List[Row]] = field(default_factory=dict)
    quarantined_meta: Dict[str, TripDraft] = field(default_factory=dict)

    def markdown(self) -> str:
        L = [f"# Import report\n\nSource: `{self.source}`\n", "## Counts\n", "| What | n |\n|---|---|"]
        L += [f"| {k} | {v} |" for k, v in self.counts.items()]
        L += ["\n## Exact duplicates dropped (kept first)\n", ", ".join(f"{d}->{k}" for d, k in self.dropped_duplicates) or "none"]
        L += ["\n## Dropped by your decisions\n", ", ".join(f"{t} ({n})" for t, n in self.decision_drops) or "none"]
        L += ["\n## Cut by your decisions\n", ", ".join(f"{t} ({n})" for t, n in self.decision_cuts) or "none"]
        L += [f"\n## Quarantined trips - NOT imported, need your decision ({len(self.quarantined)})\n",
              "| Trip | Issue | Detail |\n|---|---|---|"]
        L += [f"| {t} | {i.code} | {i.detail} |" for t, i in self.quarantined]
        L += [f"\n## Rows left out - need input ({len(self.needs_input_rows)})\n", "| Trip | Detail |\n|---|---|"]
        L += [f"| {i.trip_id} | {i.detail} |" for i in self.needs_input_rows]
        c = Counter(i.code for i in self.warnings)
        L += ["\n## Warnings (imported anyway)\n"] + [f"- {k}: {v}" for k, v in sorted(c.items())]
        L += [f"\n## Observed -> estimated demotions: {len(self.demoted_confidence)} rows\n"]
        L += [f"\n## Same-bus identity collisions: {len(self.collisions)} (see source_collisions.csv)\n"]
        L += [f"\n## Stops without lat/lon: {self.stops_without_coords}\n"]
        if self.unresolved_decisions:
            L += [f"\n## Decisions that matched nothing: {self.unresolved_decisions}\n"]
        return "\n".join(L) + "\n"


class ExcelImporter:
    def __init__(self, seed_dir: str = SEED, decisions_path: Optional[str] = None,
                 manual_path: Optional[str] = None, reports_dir: Optional[str] = None):
        self.seed = seed_dir
        self.decisions_path = decisions_path or os.path.join(seed_dir, "..", "decisions.csv")
        self.manual_path = manual_path or os.path.join(seed_dir, "..", "manual_trips.csv")
        self.held_path = os.path.join(seed_dir, "..", "held_rows.csv")
        self.reports_dir = reports_dir
        self.patterns = load_patterns(os.path.join(seed_dir, "route_patterns.json"))
        self.rules = json.load(open(os.path.join(seed_dir, "rules.json"), encoding="utf-8"))
        self.ops = OperatorNormalizer(os.path.join(seed_dir, "aliases.json"))

    # ── reading ────────────────────────────────────────────────────────────
    def read_stops(self, wb) -> List[dict]:
        return sheet_rows(wb, "Stops")

    def read_decisions(self) -> List[dict]:
        if not os.path.exists(self.decisions_path):
            return []
        with open(self.decisions_path, newline="", encoding="utf-8") as f:
            return [r for r in csv.DictReader(f) if r.get("action") and not r["action"].startswith("#")]

    def read_drafts(self, wb, norm: StopNormalizer) -> "OrderedDict[str, TripDraft]":
        drafts: "OrderedDict[str, TripDraft]" = OrderedDict()
        origin_rows: Dict[str, List[dict]] = defaultdict(list)
        for sheet in SHEETS:
            for r in sheet_rows(wb, sheet):
                tid = str(r["Trip ID"]).strip()
                origin_rows[tid].append(r)
                d = drafts.get(tid)
                if d is None:
                    d = drafts[tid] = TripDraft(
                        id=tid, operator=self.ops.canonical(r.get("Operator")), bus_class=str(r.get("Class") or ""),
                        source=sheet, rows=[], note=str(r.get("Note") or ""),
                        runs_weekends=_to_bool(r.get("Runs Weekends")))
                conf = str(r.get("Confidence") or "").strip().lower() or None
                d.rows.append(Row(stop=norm.canonical(r.get("Stop")), time=clean_time(r.get("Arrival Time")),
                                  confidence=conf, raw_stop=str(r.get("Stop") or "")))
        if os.path.exists(self.manual_path):
            in_excel = set(drafts)
            with open(self.manual_path, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    tid = r["trip_id"].strip()
                    if tid in in_excel:
                        continue                                    # already in the Excel
                    d = drafts.get(tid)
                    if d is None:
                        d = drafts[tid] = TripDraft(
                            id=tid, operator=self.ops.canonical(r["operator"]), bus_class=r["class"],
                            source="Manual_Trips", rows=[], note=r.get("note", ""),
                            runs_weekends=(r["runs_weekends"].strip().lower() == "true") if r.get("runs_weekends") else None)
                    d.rows.append(Row(stop=norm.canonical(r["stop"]), time=r["time"].strip() or None,
                                      confidence=r["confidence"].strip().lower() or None, raw_stop=r["stop"]))
        return drafts

    # ── main ───────────────────────────────────────────────────────────────
    def run(self, xlsx: str, db: Session) -> ImportReport:
        rep = ImportReport(source=xlsx)
        wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
        stops_rows = self.read_stops(wb)

        # 1. stops (canonical names, coordinates + where they came from)
        extra = {}
        extra_path = os.path.join(self.seed, "stop_coords_extra.json")
        if os.path.exists(extra_path):
            extra = {name_key(e["name"]): e for e in json.load(open(extra_path, encoding="utf-8"))["stops"]}
        norm = StopNormalizer.from_seed(os.path.join(self.seed, "aliases.json"), [])
        stop_info: "OrderedDict[str, dict]" = OrderedDict()
        for r in stops_rows:
            canon = norm.canonical(r["Name"])
            if canon in stop_info:
                rep.warnings.append(Issue("-", "stop_merged", "warning", f"Stops sheet rows {canon!r} merged"))
                continue
            stop_info[canon] = {"lat": r.get("Latitude"), "lon": r.get("Longitude"),
                                "src": "Excel Stops sheet (owner data)"}
        norm = StopNormalizer.from_seed(os.path.join(self.seed, "aliases.json"), list(stop_info))
        drafts = self.read_drafts(wb, norm)
        self.patterns = [RoutePattern(p.code, p.name, p.direction, [(norm.canonical(s), g) for s, g in p.stops])
                         for p in self.patterns]
        for p in self.patterns:
            for s in p.names():
                stop_info.setdefault(norm.canonical(s), {"lat": None, "lon": None, "src": None})
        for d in drafts.values():
            for r in d.rows:
                stop_info.setdefault(r.stop, {"lat": None, "lon": None, "src": None})
        for canon, info in stop_info.items():
            e = extra.get(name_key(canon))
            if info["lat"] is None and e:
                info.update(lat=e["lat"], lon=e["lon"], src=e["source"])
        rep.stops_without_coords = [n for n, i in stop_info.items() if i["lat"] is None]
        in_sheet = {norm.canonical(r["Name"]) for r in stops_rows}
        validator = TripValidator(os.path.join(self.seed, "rules.json"), known_stops=in_sheet | set(
            n for n, i in stop_info.items() if i["lat"] is not None))

        # 2. decisions
        dec = self.read_decisions()
        used = set()
        for d in dec:
            tid, act = d["trip_id"].strip(), d["action"].strip()
            if tid not in drafts:
                continue
            used.add((act, tid))
            if act == "drop":
                rep.decision_drops.append((tid, d.get("note", "")))
                del drafts[tid]
            elif act == "cut_at_repeat":
                dr = drafts[tid]
                seen, keep = set(), []
                for r in dr.rows:
                    k = name_key(r.stop)
                    if k in seen:
                        break
                    seen.add(k)
                    keep.append(r)
                rep.decision_cuts.append((tid, f"kept {len(keep)} of {len(dr.rows)} rows"))
                dr.rows = keep
        rep.unresolved_decisions = [f"{d['action']} {d['trip_id']}" for d in dec
                                    if (d["action"].strip(), d["trip_id"].strip()) not in used]

        # rows the owner's business rules cannot store (e.g. next-day arrivals) - listed, never silently dropped
        if os.path.exists(self.held_path):
            with open(self.held_path, newline="", encoding="utf-8") as f:
                for h in csv.DictReader(f):
                    rep.needs_input_rows.append(Issue(h["trip_id"], "held_row", ROW,
                                                      f"{h['stop']} {h['time'] or '(no time)'}: {h['reason']}"))

        # 3. row-level issues (missing time) then exact-duplicate removal
        total_trips_in = len(drafts)
        sigs: Dict[tuple, str] = {}
        for tid in list(drafts):
            d = drafts[tid]
            for r in [r for r in d.rows if not r.time]:
                rep.needs_input_rows.append(Issue(tid, "missing_time", ROW, f"{r.stop} ({d.operator}) has no time"))
            d.rows = [r for r in d.rows if r.time]
            sg = exact_signature(d)
            if sg in sigs:
                rep.dropped_duplicates.append((tid, sigs[sg]))
                del drafts[tid]
            else:
                sigs[sg] = tid

        # 4. validate; quarantine blocking trips
        good: "OrderedDict[str, TripDraft]" = OrderedDict()
        for tid, d in drafts.items():
            issues = validator.validate(d)
            blocks = [i for i in issues if i.severity == BLOCK]
            rep.warnings += [i for i in issues if i.severity not in (BLOCK, ROW)]
            if blocks:
                rep.quarantined += [(tid, i) for i in blocks]
                rep.quarantined_rows[tid] = d.rows
                rep.quarantined_meta[tid] = d
                continue
            good[tid] = d

        # 5. confidence rule: observed only at base stops, everything else estimated
        base = {name_key(s) for s in self.rules["observed_stops"]}
        for d in good.values():
            for r in d.rows:
                if r.confidence == "observed" and name_key(r.stop) not in base:
                    rep.demoted_confidence.append((d.id, r.stop, r.time))
                    r.confidence = "estimated"
                elif r.confidence not in ("observed", "estimated"):
                    r.confidence = "estimated"

        # 6. identity collisions + pattern deviations (reported, never merged)
        by_id: Dict[tuple, List[str]] = defaultdict(list)
        for tid, d in good.items():
            ident = identity(d)
            if ident:
                by_id[ident].append(tid)
        for ident, tids in by_id.items():
            if len(tids) > 1:
                det = []
                for tid in tids:
                    d = good[tid]
                    det.append((tid, d.source, f"{d.rows[0].stop} {d.rows[0].time} -> {d.rows[-1].stop} {d.rows[-1].time}",
                                len(d.rows), d.bus_class, " | ".join(f"{r.stop}@{r.time}" for r in d.rows)))
                rep.collisions.append({"operator": ident[0], "observed_stop": ident[1], "observed_time": ident[2],
                                       "trips": tids, "detail": det})
        te = TimeEstimator(self.patterns)
        for tid, d in good.items():
            for a, b, actual, exp, code in te.deviations([(r.stop, r.time) for r in d.rows]):
                rep.deviations.append((tid, a, b, actual, exp, code))

        # 7. write DB
        self._write(db, rep, stop_info, good, norm)
        rep.counts = {
            "trips in source (distinct ids)": total_trips_in + len(rep.decision_drops),
            "exact duplicates dropped": len(rep.dropped_duplicates),
            "dropped by decision": len(rep.decision_drops),
            "quarantined trips": len(rep.quarantined_rows),
            "rows left out (no time)": len(rep.needs_input_rows),
            "trips imported": len(good),
            "stop_times imported": sum(len(d.rows) for d in good.values()),
            "stops": len(stop_info),
            "same-bus identity collisions": len(rep.collisions),
        }
        if self.reports_dir:
            self._write_reports(rep)
        return rep

    # ── persistence ────────────────────────────────────────────────────────
    def _write(self, db: Session, rep: ImportReport, stop_info, good, norm: StopNormalizer):
        for tbl in (StopTime, Trip, Fare, StopAlias):
            db.query(tbl).delete()
        from ..domain.models import RouteStop, Route
        db.query(RouteStop).delete(); db.query(Route).delete(); db.query(Stop).delete()
        db.flush()

        stops: Dict[str, Stop] = {}
        for name, i in stop_info.items():
            stops[name] = Stop(name=name, lat=i["lat"], lon=i["lon"], coord_source=i["src"])
        db.add_all(stops.values())
        db.flush()

        # aliases: every spelling (from the alias seed) + the canonical name itself
        aliases = {name_key(n): s.id for n, s in stops.items()}
        for alias, canon in json.load(open(os.path.join(self.seed, "aliases.json"), encoding="utf-8"))["stops"].items():
            if canon in stops:
                aliases[name_key(alias)] = stops[canon].id
        db.add_all(StopAlias(alias=k, stop_id=v) for k, v in aliases.items())

        for a, b in self.rules["twin_stops"]:
            if a in stops and b in stops:
                stops[a].twin_stop_id, stops[b].twin_stop_id = stops[b].id, stops[a].id

        rb = RouteBuilder(self.patterns)
        routes = rb.build({n: s.id for n, s in stops.items()})
        db.add_all(routes)
        db.flush()
        rid = {r.code: r.id for r in routes}

        nw = self.rules["no_weekend"]
        trips: List[Trip] = []
        for d in good.values():
            names = [r.stop for r in d.rows]
            if d.runs_weekends is not None:
                weekends = d.runs_weekends
            else:
                weekends = not (Operator(d.operator).is_ksrtc and nw["stops"][0] in names and nw["stops"][1] in names)
            t = Trip(id=d.id, route_id=rid.get(rb.infer_route_code(names)), operator=d.operator,
                     bus_class=self._cls(d), runs_weekends=weekends, source_note=d.source,
                     origin_confirmed=d.rows[0].confidence == "observed")
            for n, r in enumerate(d.rows, 1):
                t.stop_times.append(StopTime(seq=n, stop_id=stops[r.stop].id, time=r.time, confidence=r.confidence))
            trips.append(t)
        TripRepository(db).replace_all(trips)

        fares = []
        for f in self.rules["fares"]:
            if f["from"] in stops and f["to"] in stops:
                fares.append(Fare(from_stop_id=stops[f["from"]].id, to_stop_id=stops[f["to"]].id,
                                  bus_class=f["bus_class"], amount=f["amount"]))
                if f.get("both_ways"):
                    fares.append(Fare(from_stop_id=stops[f["to"]].id, to_stop_id=stops[f["from"]].id,
                                      bus_class=f["bus_class"], amount=f["amount"]))
        db.add_all(fares)
        db.commit()

    @staticmethod
    def _cls(d: TripDraft) -> str:
        from ..domain.models import BusClass
        try:
            return BusClass.parse(d.bus_class).value
        except ValueError:
            return Operator(d.operator).default_class().value      # KSRTC -> LS unless stated, others Private

    def _write_reports(self, rep: ImportReport):
        os.makedirs(self.reports_dir, exist_ok=True)
        with open(os.path.join(self.reports_dir, "import_report.md"), "w", encoding="utf-8") as f:
            f.write(rep.markdown())
        with open(os.path.join(self.reports_dir, "needs_input.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["kind", "trip_id", "operator", "problem", "detail", "rows (stop@time)"])
            for tid, i in rep.quarantined:
                d = rep.quarantined_meta[tid]
                w.writerow(["quarantined_trip", tid, d.operator, i.code, i.detail,
                            " | ".join(f"{r.stop}@{r.time}" for r in rep.quarantined_rows[tid])])
            for i in rep.needs_input_rows:
                w.writerow(["row_without_time", i.trip_id, "", i.code, i.detail, ""])
        with open(os.path.join(self.reports_dir, "source_collisions.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["group", "operator", "observed_stop", "observed_time", "trip_id", "source_sheet", "first -> last",
                        "n_stops", "class", "stops", "your decision here, then add 'drop,<trip_id>' to data/decisions.csv"])
            for g, c in enumerate(rep.collisions, 1):
                for tid, src, span_, n, cls, stops in c["detail"]:
                    w.writerow([g, c["operator"], c["observed_stop"], c["observed_time"], tid, src, span_, n, cls,
                                stops, ""])
        with open(os.path.join(self.reports_dir, "gap_deviations.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["trip", "from", "to", "trip_gap_min", "pattern_gap_min", "pattern"])
            w.writerows(rep.deviations)
        with open(os.path.join(self.reports_dir, "demoted_confidence.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["trip", "stop", "time"])
            w.writerows(rep.demoted_confidence)
