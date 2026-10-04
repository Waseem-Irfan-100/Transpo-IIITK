from typing import List, Optional

from pydantic import BaseModel


class StopOut(BaseModel):
    id: int
    name: str
    lat: Optional[float] = None
    lon: Optional[float] = None
    coord_source: Optional[str] = None
    twin: Optional[str] = None

    class Config:
        from_attributes = True


class BusOut(BaseModel):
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
    fare: Optional[int] = None
    from_confidence: str
    origin_confirmed: bool
    free_for_women: bool = False


class TripStopOut(BaseModel):
    seq: int
    stop: str
    time: str
    confidence: str
    lat: Optional[float] = None
    lon: Optional[float] = None


class TripOut(BaseModel):
    trip_id: str
    operator: str
    bus_class: str
    runs_weekends: bool
    origin_confirmed: bool
    route: Optional[str] = None
    source_note: Optional[str] = None
    stops: List[TripStopOut]


class RouteStopOut(BaseModel):
    seq: int
    stop: str
    offset_min_from_prev: Optional[int] = None


class RouteOut(BaseModel):
    id: int
    code: Optional[str] = None
    name: str
    direction: Optional[str] = None
    stops: List[RouteStopOut]


class FareOut(BaseModel):
    from_stop: str
    to_stop: str
    bus_class: str
    amount: int
