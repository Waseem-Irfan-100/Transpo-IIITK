"""Route patterns -> estimated times. Gaps come from data/seed/route_patterns.json (owner-defined), never from code."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List, Optional, Tuple

from ..domain.models import hhmm_to_min, min_to_hhmm


@dataclass
class RoutePattern:
    code: str
    name: str
    direction: str
    stops: List[Tuple[str, Optional[int]]]      # (stop name, gap in minutes to the NEXT stop or None)

    def names(self) -> List[str]:
        return [s for s, _ in self.stops]

    def gap_between(self, a: str, b: str) -> Optional[int]:
        """Total pattern minutes from a to b (a before b); None when any gap in between is undefined."""
        n = self.names()
        if a not in n or b not in n or n.index(a) >= n.index(b):
            return None
        total = 0
        for i in range(n.index(a), n.index(b)):
            g = self.stops[i][1]
            if g is None:
                return None
            total += g
        return total


def load_patterns(path: str) -> List[RoutePattern]:
    doc = json.load(open(path, encoding="utf-8"))
    return [RoutePattern(r["code"], r["name"], r["direction"], [(s, g) for s, g in r["stops"]])
            for r in doc["routes"]]


class TimeEstimator:
    """Anchor on one observed time; extend forwards/backwards by the pattern's gaps; everything else 'estimated'."""

    def __init__(self, patterns: List[RoutePattern]):
        self.patterns = {p.code: p for p in patterns}

    def estimate(self, code: str, anchor_stop: str, anchor_time: str, first: Optional[str] = None,
                 last: Optional[str] = None):
        """Returns (rows, blocked). rows = [(stop, 'HH:MM', confidence)] in running order.
        blocked = stops that could not be timed because a gap is undefined (needs owner input)."""
        p = self.patterns[code]
        names = p.names()
        i0 = names.index(anchor_stop)
        lo = names.index(first) if first else 0
        hi = names.index(last) if last else len(names) - 1
        t0 = hhmm_to_min(anchor_time)
        out = {i0: (anchor_stop, anchor_time, "observed")}
        blocked: List[str] = []
        t = t0
        for i in range(i0 + 1, hi + 1):                       # forwards
            g = p.stops[i - 1][1]
            if g is None:
                blocked += names[i:hi + 1]
                break
            t += g
            out[i] = (names[i], min_to_hhmm(t % 1440), "estimated")
        t = t0
        for i in range(i0 - 1, lo - 1, -1):                   # backwards
            g = p.stops[i][1]
            if g is None:
                blocked += names[lo:i + 1]
                break
            t -= g
            out[i] = (names[i], min_to_hhmm(t % 1440), "estimated")
        return [out[i] for i in sorted(out)], blocked

    def deviations(self, stops: List[Tuple[str, str]]):
        """Compare a trip's own consecutive gaps with the owner's patterns (information only, never auto-fixed).
        stops = [(name, 'HH:MM')]. Yields (a, b, actual, pattern, route_code)."""
        for (a, ta), (b, tb) in zip(stops, stops[1:]):
            actual = hhmm_to_min(tb) - hhmm_to_min(ta)
            for p in self.patterns.values():
                exp = p.gap_between(a, b)
                if exp is not None and exp != actual:
                    yield a, b, actual, exp, p.code
                    break
