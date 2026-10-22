"""A -> B search. The single rule: a bus is returned iff ONE trip visits A and LATER visits B."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from ..domain.models import hhmm_to_min
from ..repositories import FareRepository, StopRepository, TripRepository
from .stop_normalizer import StopNormalizer


class SearchError(ValueError):
    pass


@dataclass
class BusResult:
    trip_id: str
    operator: str
    bus_class: str
    from_stop: str
    to_stop: str
    departs: str
    arrives: str
    duration_min: int
    towards: str
    nearby: bool
    runs_weekends: bool
    fare: Optional[int]
    from_confidence: str
    origin_confirmed: bool
    free_for_women: bool = False        # KSRTC LS (ordinary) concession


class TripSearchService:
    def __init__(self, stops: StopRepository, trips: TripRepository, fares: FareRepository):
        self.stops, self.trips, self.fares = stops, trips, fares
        self.norm = StopNormalizer.from_alias_table(stops.alias_map())

    def resolve_stop(self, name: str):
        sid = self.norm.resolve(name)
        if sid is None:
            raise SearchError(f"Unknown stop: {name!r}")       # never silently map to another stop
        return self.stops.get(sid)

    def search(self, from_name: str, to_name: str, after: str = "00:00") -> List[BusResult]:
        a, b = self.resolve_stop(from_name), self.resolve_stop(to_name)
        if a.id == b.id:
            raise SearchError("From and To are the same stop")
        legs = [(b, False)]
        if b.twin_stop_id and b.twin_stop_id != a.id:                  # Ernakulam <-> Vyttila
            legs.append((self.stops.get(b.twin_stop_id), True))
        results: List[BusResult] = []
        seen = set()
        for target, nearby in legs:
            hits = [h for h in self.trips.find_between(a.id, target.id, after) if h.trip_id not in seen]
            seen.update(h.trip_id for h in hits)
            tr = self.trips.get_many([h.trip_id for h in hits])
            term = self.trips.terminus_names([h.trip_id for h in hits])
            for h in hits:
                t = tr[h.trip_id]
                results.append(BusResult(
                    trip_id=t.id, operator=t.operator, bus_class=t.bus_class,
                    from_stop=a.name, to_stop=target.name, departs=h.a_time, arrives=h.b_time,
                    duration_min=(hhmm_to_min(h.b_time) - hhmm_to_min(h.a_time)) % 1440,  # overnight trips wrap
                    towards=term.get(t.id, target.name), nearby=nearby, runs_weekends=bool(t.runs_weekends),
                    fare=self.fares.lookup(a.id, target.id, t.bus_class),
                    from_confidence=h.a_conf, origin_confirmed=bool(t.origin_confirmed),
                    free_for_women=(t.operator.upper() == "KSRTC" and t.bus_class == "LS")))
        results.sort(key=lambda r: (r.departs, r.arrives, r.trip_id))
        return results

    def destinations(self, from_name: str):
        a = self.resolve_stop(from_name)
        return self.stops.reachable_from(a.id)
