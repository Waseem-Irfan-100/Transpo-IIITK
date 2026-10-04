"""Thin HTTP layer: validates input, calls services/repositories, shapes output. No bus logic here."""
from dataclasses import asdict
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..repositories import FareRepository, RouteRepository, StopRepository, TripRepository
from ..services.trip_search_service import SearchError, TripSearchService
from . import schemas as S

TIME_PATTERN = r"^([01]\d|2[0-3]):[0-5]\d$"


def search_service(db: Session = Depends(get_db)) -> TripSearchService:
    return TripSearchService(StopRepository(db), TripRepository(db), FareRepository(db))


# ── /stops ────────────────────────────────────────────────────────────────────
stops_router = APIRouter(prefix="/stops", tags=["stops"])


def _stop_out(s, names) -> S.StopOut:
    return S.StopOut(id=s.id, name=s.name, lat=s.lat, lon=s.lon, coord_source=s.coord_source,
                     twin=names.get(s.twin_stop_id))


@stops_router.get("", response_model=List[S.StopOut])
def list_stops(searchable: bool = Query(False, description="only stops some trip visits (From dropdown)"),
               db: Session = Depends(get_db)):
    repo = StopRepository(db)
    names = repo.names_by_id()
    return [_stop_out(s, names) for s in (repo.searchable() if searchable else repo.list_all())]


# ── /trips ────────────────────────────────────────────────────────────────────
trips_router = APIRouter(prefix="/trips", tags=["trips"])


@trips_router.get("/search", response_model=List[S.BusOut])
def search(from_stop: str = Query(..., min_length=1), to_stop: str = Query(..., min_length=1),
           after: str = Query("00:00", pattern=TIME_PATTERN), svc: TripSearchService = Depends(search_service)):
    try:
        return [S.BusOut(**asdict(r)) for r in svc.search(from_stop, to_stop, after)]
    except SearchError as e:
        raise HTTPException(404 if str(e).startswith("Unknown") else 400, str(e))


@trips_router.get("/destinations", response_model=List[S.StopOut])
def destinations(from_stop: str = Query(..., min_length=1), svc: TripSearchService = Depends(search_service),
                 db: Session = Depends(get_db)):
    """Only stops that some trip reaches AFTER from_stop (feeds the To dropdown)."""
    try:
        names = StopRepository(db).names_by_id()
        return [_stop_out(s, names) for s in svc.destinations(from_stop)]
    except SearchError as e:
        raise HTTPException(404, str(e))


@trips_router.get("/{trip_id}", response_model=S.TripOut)
def trip_detail(trip_id: str, db: Session = Depends(get_db)):
    """Full ordered stop list with times - matched by trip_id only, never by time proximity."""
    t = TripRepository(db).get(trip_id)
    if not t:
        raise HTTPException(404, "Trip not found")
    route = None
    if t.route_id:
        r = RouteRepository(db).get(t.route_id)
        route = r.code if r else None
    return S.TripOut(
        trip_id=t.id, operator=t.operator, bus_class=t.bus_class, runs_weekends=bool(t.runs_weekends),
        origin_confirmed=bool(t.origin_confirmed), route=route, source_note=t.source_note,
        stops=[S.TripStopOut(seq=st.seq, stop=st.stop.name, time=st.time, confidence=st.confidence,
                             lat=st.stop.lat, lon=st.stop.lon) for st in t.stop_times])


# ── /routes ───────────────────────────────────────────────────────────────────
routes_router = APIRouter(prefix="/routes", tags=["routes"])


def _route_out(r) -> S.RouteOut:
    return S.RouteOut(id=r.id, code=r.code, name=r.name, direction=r.direction,
                      stops=[S.RouteStopOut(seq=rs.seq, stop=rs.stop.name,
                                            offset_min_from_prev=rs.offset_min_from_prev) for rs in r.stops])


@routes_router.get("", response_model=List[S.RouteOut])
def list_routes(db: Session = Depends(get_db)):
    return [_route_out(r) for r in RouteRepository(db).list_all()]


@routes_router.get("/{route_id}", response_model=S.RouteOut)
def get_route(route_id: int, db: Session = Depends(get_db)):
    r = RouteRepository(db).get(route_id)
    if not r:
        raise HTTPException(404, "Route not found")
    return _route_out(r)


# ── /fares ────────────────────────────────────────────────────────────────────
fares_router = APIRouter(prefix="/fares", tags=["fares"])


@fares_router.get("", response_model=List[S.FareOut])
def list_fares(db: Session = Depends(get_db)):
    names = StopRepository(db).names_by_id()
    return [S.FareOut(from_stop=names[f.from_stop_id], to_stop=names[f.to_stop_id], bus_class=f.bus_class,
                      amount=f.amount) for f in FareRepository(db).list_all()]


ALL_ROUTERS = (stops_router, trips_router, routes_router, fares_router)
