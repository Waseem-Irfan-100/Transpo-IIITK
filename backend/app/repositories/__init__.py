"""Persistence layer. The ONLY place that touches SQL."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session, joinedload

from ..domain.models import Fare, Route, RouteStop, Stop, StopAlias, StopTime, Trip


@dataclass
class Hit:
    """One raw (trip, A, B) match returned by the repository."""
    trip_id: str
    a_seq: int
    b_seq: int
    a_time: str
    b_time: str
    a_conf: str


class StopRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_all(self) -> List[Stop]:
        return self.db.query(Stop).order_by(Stop.name).all()

    def get(self, stop_id: int) -> Optional[Stop]:
        return self.db.get(Stop, stop_id)

    def get_by_name(self, name: str) -> Optional[Stop]:
        return self.db.query(Stop).filter(Stop.name == name).one_or_none()

    def id_by_alias(self, alias_key: str) -> Optional[int]:
        row = self.db.get(StopAlias, alias_key)
        return row.stop_id if row else None

    def alias_map(self) -> Dict[str, int]:
        return {a.alias: a.stop_id for a in self.db.query(StopAlias).all()}

    def names_by_id(self) -> Dict[int, str]:
        return {s.id: s.name for s in self.db.query(Stop).all()}

    def reachable_from(self, stop_id: int) -> List[Stop]:
        """Stops that at least one trip visits AFTER stop_id."""
        rows = self.db.execute(text("""
            SELECT DISTINCT b.stop_id FROM stop_times a
            JOIN stop_times b ON b.trip_id = a.trip_id AND b.seq > a.seq
            WHERE a.stop_id = :a AND b.stop_id <> :a"""), {"a": stop_id}).all()
        ids = [r[0] for r in rows]
        if not ids:
            return []
        return self.db.query(Stop).filter(Stop.id.in_(ids)).order_by(Stop.name).all()

    def origins_to(self, stop_id: int) -> List[Stop]:
        rows = self.db.execute(text("""
            SELECT DISTINCT a.stop_id FROM stop_times a
            JOIN stop_times b ON b.trip_id = a.trip_id AND b.seq > a.seq
            WHERE b.stop_id = :b AND a.stop_id <> :b"""), {"b": stop_id}).all()
        ids = [r[0] for r in rows]
        return self.db.query(Stop).filter(Stop.id.in_(ids)).order_by(Stop.name).all() if ids else []

    def searchable(self) -> List[Stop]:
        """Stops that appear in at least one trip AND have destinations."""
        rows = self.db.execute(text("""
            SELECT DISTINCT a.stop_id FROM stop_times a
            JOIN stop_times b ON b.trip_id = a.trip_id AND b.seq > a.seq
        """)).all()
        ids = [r[0] for r in rows]
        if not ids:
            return []
        return self.db.query(Stop).filter(Stop.id.in_(ids)).order_by(Stop.name).all()


class TripRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, trip_id: str) -> Optional[Trip]:
        return (self.db.query(Trip).options(joinedload(Trip.stop_times).joinedload(StopTime.stop))
                .filter(Trip.id == trip_id).one_or_none())

    def get_many(self, ids: List[str]) -> Dict[str, Trip]:
        if not ids:
            return {}
        rows = self.db.query(Trip).filter(Trip.id.in_(ids)).all()
        return {t.id: t for t in rows}

    def trip_stop_ids(self, trip_id: str) -> List[int]:
        return [r[0] for r in self.db.execute(
            text("SELECT stop_id FROM stop_times WHERE trip_id=:t ORDER BY seq"), {"t": trip_id})]

    def terminus_names(self, trip_ids: List[str]) -> Dict[str, str]:
        if not trip_ids:
            return {}
        q = text("""SELECT st.trip_id, s.name FROM stop_times st JOIN stops s ON s.id = st.stop_id
                    WHERE st.trip_id IN :ids AND st.seq = (SELECT MAX(seq) FROM stop_times WHERE trip_id = st.trip_id)"""
                 ).bindparams(bindparam("ids", expanding=True))
        return {r[0]: r[1] for r in self.db.execute(q, {"ids": trip_ids})}

    def find_between(self, from_id: int, to_id: int, after: str = "00:00") -> List[Hit]:
        """Trips visiting from_id and LATER to_id. One Hit per trip (earliest A, earliest B after it)."""
        rows = self.db.execute(text("""
            SELECT a.trip_id, a.seq, b.seq, a.time, b.time, a.confidence
            FROM stop_times a JOIN stop_times b ON b.trip_id = a.trip_id AND b.seq > a.seq
            WHERE a.stop_id = :a AND b.stop_id = :b AND a.time >= :after
            ORDER BY a.trip_id, a.seq, b.seq"""), {"a": from_id, "b": to_id, "after": after}).all()
        seen: Dict[str, Hit] = {}
        for tid, aseq, bseq, at, bt, conf in rows:
            if tid not in seen:
                seen[tid] = Hit(tid, aseq, bseq, at, bt, conf)
        return list(seen.values())

    def replace_all(self, trips: List[Trip]) -> None:
        """Idempotent reload of trips + stop_times."""
        self.db.query(StopTime).delete()
        self.db.query(Trip).delete()
        self.db.add_all(trips)

    def counts(self) -> Dict[str, int]:
        return {"trips": self.db.query(Trip).count(), "stop_times": self.db.query(StopTime).count()}


class RouteRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_all(self) -> List[Route]:
        return (self.db.query(Route).options(joinedload(Route.stops).joinedload(RouteStop.stop))
                .order_by(Route.id).all())

    def get(self, route_id: int) -> Optional[Route]:
        return (self.db.query(Route).options(joinedload(Route.stops).joinedload(RouteStop.stop))
                .filter(Route.id == route_id).one_or_none())

    def replace_all(self, routes: List[Route]) -> None:
        self.db.query(RouteStop).delete()
        self.db.query(Route).delete()
        self.db.add_all(routes)


class FareRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_all(self) -> List[Fare]:
        return self.db.query(Fare).all()

    def lookup(self, from_id: int, to_id: int, bus_class: str) -> Optional[int]:
        for cls in (bus_class, "ANY"):
            f = (self.db.query(Fare).filter(Fare.from_stop_id == from_id, Fare.to_stop_id == to_id,
                                            Fare.bus_class == cls).one_or_none())
            if f:
                return f.amount
        return None

    def replace_all(self, fares: List[Fare]) -> None:
        self.db.query(Fare).delete()
        self.db.add_all(fares)
