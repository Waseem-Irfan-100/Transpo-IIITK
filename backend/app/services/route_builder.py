"""Builds Route / RouteStop rows from the owner's patterns and infers which route a trip follows."""
from __future__ import annotations

from typing import Dict, List, Optional, Sequence

from ..domain.models import Route, RouteStop
from .time_estimator import RoutePattern


class RouteBuilder:
    def __init__(self, patterns: List[RoutePattern]):
        self.patterns = patterns

    def build(self, stop_ids_by_name: Dict[str, int]) -> List[Route]:
        routes: List[Route] = []
        for p in self.patterns:
            r = Route(code=p.code, name=p.name, direction=p.direction)
            prev_gap: Optional[int] = None
            for seq, (name, gap) in enumerate(p.stops, 1):
                r.stops.append(RouteStop(seq=seq, stop_id=stop_ids_by_name[name], offset_min_from_prev=prev_gap))
                prev_gap = gap
            routes.append(r)
        return routes

    def infer_route_code(self, stop_names: Sequence[str]) -> Optional[str]:
        """A route is assigned only when EXACTLY ONE pattern contains every stop of the trip in order
        (either direction). Anything ambiguous or unmatched stays NULL - no guessing."""
        if len(stop_names) < 2:
            return None
        hits = []
        for p in self.patterns:
            names = p.names()
            for seq in (list(stop_names), list(reversed(stop_names))):
                if all(s in names for s in seq):
                    idx = [names.index(s) for s in seq]
                    if all(b > a for a, b in zip(idx, idx[1:])):
                        hits.append(p.code)
                        break
        return hits[0] if len(hits) == 1 else None
