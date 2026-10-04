"""
Trip-based bus search for Transpo.

Tables  : trips, trip_stops   (one row per stop per trip, in running order)
Router  : GET /trips/search?from_stop=&to_stop=&after=HH:MM
          GET /trips/{trip_id}            (full stop list, for info dropdown / route map)
          GET /trips/stops/list           (every searchable stop, for the From/To dropdowns)

A bus is returned when ONE trip visits from_stop and later visits to_stop.
That is the whole rule. Direction needs no special handling, because order inside the trip decides it.
"""
import re
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Index, text
from sqlalchemy.orm import Session, relationship

from .database import Base, get_db

# ── Stop-name normalisation: every spelling seen in your sheets → one stop_key ──
ALIASES = {
    "nechipuzhoor": "nechiphuzhoor", "nechiphuzhoor": "nechiphuzhoor",
    "kanjirapally": "kanjirappally", "mundakayam": "mundakkayam",
    "kattappana": "kattapana", "ranni": "ranny", "seethathodu": "seethathode",
    "thulapally": "thulapalli", "peermade": "peermedu",
    "vyttila": "vyttila", "vyttila hub": "vyttila", "vytilla": "vyttila",
    "iiitk gate": "iiit kottayam gate", "iiitk": "iiit kottayam gate",
    "iiit kottayam": "iiit kottayam gate", "kuthuparamba": "kuthuparamba",
}
def stop_key(name: str) -> str:
    s = re.sub(r"\s+", " ", (name or "").strip().lower())
    return ALIASES.get(s, s)


class Trip(Base):
    __tablename__ = "trips"
    trip_id   = Column(String, primary_key=True)
    operator  = Column(String, index=True)
    bus_class = Column(String)            # LS / FP / SF / Private
    origin    = Column(String)            # first stop (display)
    terminus  = Column(String)            # last stop (display)
    stops     = relationship("TripStop", back_populates="trip",
                             order_by="TripStop.seq", cascade="all, delete-orphan")

class TripStop(Base):
    __tablename__ = "trip_stops"
    id        = Column(Integer, primary_key=True)
    trip_id   = Column(String, ForeignKey("trips.trip_id"), index=True)
    seq       = Column(Integer)           # 1,2,3… running order
    stop_key  = Column(String)            # normalised, used for matching
    stop_name = Column(String)            # display name
    time      = Column(String)            # "HH:MM" 24h
    confidence = Column(String, nullable=True)   # observed / estimated
    lat       = Column(Float, nullable=True)
    lon       = Column(Float, nullable=True)
    trip      = relationship("Trip", back_populates="stops")
    __table_args__ = (Index("ix_ts_stop_trip_seq", "stop_key", "trip_id", "seq"),)


def _mins(t: str) -> int:
    h, m = t.split(":"); return int(h) * 60 + int(m)

TWINS = {"ernakulam": "vyttila", "vyttila": "ernakulam"}   # same hub for passengers; shown as "near by"

class SearchResult(BaseModel):
    trip_id: str
    operator: Optional[str]
    bus_class: Optional[str]
    origin: Optional[str]
    terminus: Optional[str]
    from_stop: str
    to_stop: str
    departs: str
    arrives: str
    duration_min: int
    stops_between: int
    from_confidence: Optional[str] = None
    nearby: bool = False        # True when matched via the twin city (Ernakulam <-> Vyttila)
    via_gate: bool = False      # trip also serves IIITK Gate (KSRTC gate buses skip weekends)

class StopOut(BaseModel):
    key: str
    name: str
    lat: Optional[float] = None
    lon: Optional[float] = None


router = APIRouter(prefix="/trips", tags=["trips"])

SEARCH_SQL = text("""
SELECT t.trip_id, t.operator, t.bus_class, t.origin, t.terminus,
       a.stop_name AS from_name, b.stop_name AS to_name,
       a.time AS departs, b.time AS arrives, (b.seq - a.seq) AS hops, a.confidence,
       EXISTS (SELECT 1 FROM trip_stops g WHERE g.trip_id = a.trip_id
               AND g.stop_key = 'iiit kottayam gate') AS via_gate
FROM trip_stops a
JOIN trip_stops b ON b.trip_id = a.trip_id AND b.seq > a.seq
JOIN trips t      ON t.trip_id = a.trip_id
WHERE a.stop_key = :frm AND b.stop_key = :to AND a.time >= :after
ORDER BY a.time, b.time
""")

@router.get("/search", response_model=List[SearchResult])
def search_trips(from_stop: str = Query(..., min_length=1),
                 to_stop: str = Query(..., min_length=1),
                 after: str = Query("00:00", pattern=r"^\d{2}:\d{2}$"),
                 twin: bool = Query(True, description="also include Ernakulam<->Vyttila twin city"),
                 db: Session = Depends(get_db)):
    frm, to = stop_key(from_stop), stop_key(to_stop)
    if frm == to:
        raise HTTPException(400, "From and To are the same stop")

    def run(target):
        return db.execute(SEARCH_SQL, {"frm": frm, "to": target, "after": after}).mappings().all()

    out, seen = [], set()
    def add(rows, nearby):
        for r in rows:
            if r["trip_id"] in seen: continue
            seen.add(r["trip_id"])
            out.append(SearchResult(
                trip_id=r["trip_id"], operator=r["operator"], bus_class=r["bus_class"],
                origin=r["origin"], terminus=r["terminus"],
                from_stop=r["from_name"], to_stop=r["to_name"],
                departs=r["departs"], arrives=r["arrives"],
                duration_min=_mins(r["arrives"]) - _mins(r["departs"]),
                stops_between=r["hops"] - 1, from_confidence=r["confidence"],
                nearby=nearby, via_gate=bool(r["via_gate"])))
    add(run(to), False)
    if twin and to in TWINS and TWINS[to] != frm:
        add(run(TWINS[to]), True)
    out.sort(key=lambda r: (r.departs, r.arrives))
    return out

@router.get("/destinations", response_model=List[str])
def destinations(from_stop: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    """Every stop that some trip reaches AFTER from_stop (feeds the To dropdown)."""
    frm = stop_key(from_stop)
    rows = db.execute(text("""
        SELECT s.stop_key, s.n FROM (SELECT stop_key, MIN(stop_name) AS n FROM trip_stops GROUP BY stop_key) s
        WHERE s.stop_key <> :frm AND s.stop_key IN (
            SELECT b.stop_key FROM trip_stops a JOIN trip_stops b
              ON b.trip_id = a.trip_id AND b.seq > a.seq WHERE a.stop_key = :frm)
        ORDER BY s.n"""), {"frm": frm}).all()
    return [r[1] for r in rows]

@router.get("/stops/list", response_model=List[StopOut])
def list_stops(db: Session = Depends(get_db)):
    rows = db.execute(text(
        "SELECT stop_key, MIN(stop_name) n, MAX(lat) lat, MAX(lon) lon "
        "FROM trip_stops GROUP BY stop_key ORDER BY n")).all()
    return [StopOut(key=r[0], name=r[1], lat=r[2], lon=r[3]) for r in rows]

@router.get("/{trip_id}")
def trip_detail(trip_id: str, db: Session = Depends(get_db)):
    t = db.get(Trip, trip_id)
    if not t: raise HTTPException(404, "Trip not found")
    return {"trip_id": t.trip_id, "operator": t.operator, "bus_class": t.bus_class,
            "stops": [{"seq": s.seq, "stop": s.stop_name, "time": s.time,
                       "confidence": s.confidence, "lat": s.lat, "lon": s.lon} for s in t.stops]}
