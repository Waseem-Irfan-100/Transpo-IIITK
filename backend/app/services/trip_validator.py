"""Business-rule validation. Reports issues; never edits data."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..domain.models import TIME_RE, BusClass, Operator, hhmm_to_min
from .stop_normalizer import name_key

# severities
BLOCK = "blocking"      # trip is quarantined (not imported) until the owner decides
ROW = "row"             # offending row is left out and listed in needs-input
WARN = "warning"        # imported, but reported


@dataclass
class Row:
    stop: str                       # canonical stop name
    time: Optional[str]             # 'HH:MM' or None
    confidence: Optional[str]
    raw_stop: str = ""


@dataclass
class TripDraft:
    id: str
    operator: str                   # canonical
    bus_class: str
    source: str                     # Trips_Full | New_Trips | Manual_Trips
    rows: List[Row]
    runs_weekends: Optional[bool] = None
    note: str = ""


@dataclass
class Issue:
    trip_id: str
    code: str
    severity: str
    detail: str


class TripValidator:
    def __init__(self, rules_path: str, known_stops: Optional[set] = None):
        r = json.load(open(rules_path, encoding="utf-8"))
        self.observed_stops = {name_key(s) for s in r["observed_stops"]}
        self.strict_gaps = r["strict_gaps"]
        self.ksrtc_classes = set(r["ksrtc_classes"])
        self.known_stops = known_stops

    def validate(self, t: TripDraft) -> List[Issue]:
        out: List[Issue] = []
        add = lambda code, sev, d: out.append(Issue(t.id, code, sev, d))  # noqa: E731

        op = Operator(t.operator)
        try:
            cls = BusClass.parse(t.bus_class)
            if op.is_ksrtc and cls not in (BusClass.LS, BusClass.FP, BusClass.SF):
                add("class_rule", WARN, f"KSRTC bus has class {t.bus_class}")
            if not op.is_ksrtc and cls != BusClass.PRIVATE:
                add("class_rule", WARN, f"non-KSRTC operator {t.operator} has class {t.bus_class}")
        except ValueError:
            add("class_unknown", WARN, f"unknown class {t.bus_class!r}")

        timed = [r for r in t.rows if r.time]
        for r in t.rows:
            if not r.time:
                add("missing_time", ROW, f"{r.stop}: no time")
            elif not TIME_RE.match(r.time):
                add("bad_time_format", BLOCK, f"{r.stop}: {r.time!r}")
            if self.known_stops is not None and r.stop not in self.known_stops:
                add("unknown_stop", WARN, f"{r.raw_stop or r.stop} not in Stops sheet (no lat/lon)")

        if any(i.code == "bad_time_format" for i in out):
            return out
        if len(timed) < 2:
            add("too_few_stops", BLOCK, f"{len(timed)} timed stop(s)")
            return out

        seen: Dict[str, int] = {}
        for i, r in enumerate(timed):
            k = name_key(r.stop)
            if k in seen:
                add("repeated_stop", BLOCK,
                    f"{r.stop} at {timed[seen[k]].time} and again at {r.time} (row {seen[k] + 1} and {i + 1}, "
                    f"+{hhmm_to_min(r.time) - hhmm_to_min(timed[seen[k]].time)} min)")
            else:
                seen[k] = i
        for a, b in zip(timed, timed[1:]):
            if hhmm_to_min(b.time) < hhmm_to_min(a.time):
                add("not_ascending", BLOCK, f"{a.stop} {a.time} -> {b.stop} {b.time}")

        for r in timed:
            if r.confidence == "observed" and name_key(r.stop) not in self.observed_stops:
                add("observed_outside_base", WARN, f"{r.stop} {r.time} marked observed (only base stops count)")
            if r.confidence not in ("observed", "estimated"):
                add("confidence_missing", WARN, f"{r.stop} {r.time}: confidence {r.confidence!r}")
        if not any(r.confidence == "observed" and name_key(r.stop) in self.observed_stops for r in timed):
            add("no_observed_anchor", WARN, "no observed base-stop time in this trip")

        idx = {name_key(r.stop): r for r in timed}
        for g in self.strict_gaps:
            a, b = idx.get(name_key(g["a"])), idx.get(name_key(g["b"]))
            if a and b and abs(hhmm_to_min(b.time) - hhmm_to_min(a.time)) != g["minutes"]:
                add("strict_gap", WARN, f"{g['a']}<->{g['b']} is "
                    f"{abs(hhmm_to_min(b.time) - hhmm_to_min(a.time))} min, rule is {g['minutes']}")
        return out


def exact_signature(t: TripDraft) -> Tuple:
    """Two trips with the same operator and the same (stop, time) sequence are the same bus entered twice."""
    return (name_key(t.operator), tuple((name_key(r.stop), r.time) for r in t.rows if r.time))


def identity(t: TripDraft) -> Optional[Tuple]:
    """Physical-bus identity = operator + first observed (stop, time)."""
    for r in t.rows:
        if r.time and r.confidence == "observed":
            return (name_key(t.operator), name_key(r.stop), r.time, name_key(t.rows[-1].stop))
    return None
