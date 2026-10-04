"""Domain entities for the bus-timing engine (SQLAlchemy ORM, shared Base with the rest of the app)."""
from __future__ import annotations

import enum
import re
from dataclasses import dataclass

from sqlalchemy import (Boolean, Column, Float, ForeignKey, Index, Integer, String, UniqueConstraint)
from sqlalchemy.orm import relationship

from ..database import Base


# ── value objects ───────────────────────────────────────────────────────────
class BusClass(str, enum.Enum):
    LS = "LS"
    FP = "FP"
    SF = "SF"
    PRIVATE = "Private"

    @classmethod
    def parse(cls, raw) -> "BusClass":
        v = str(raw).strip().lower()
        if v == "private":
            return cls.PRIVATE
        return cls(v.upper())


@dataclass(frozen=True)
class Operator:
    """Canonical operator. Every non-KSRTC operator is Private; KSRTC defaults to LS."""
    name: str

    @property
    def is_ksrtc(self) -> bool:
        return self.name.upper() == "KSRTC"

    def default_class(self) -> BusClass:
        return BusClass.LS if self.is_ksrtc else BusClass.PRIVATE


def hhmm_to_min(t: str) -> int:
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def min_to_hhmm(v: int) -> str:
    return "%02d:%02d" % divmod(v, 60)


TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


# ── tables ──────────────────────────────────────────────────────────────────
class Stop(Base):
    __tablename__ = "stops"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    coord_source = Column(String, nullable=True)          # where lat/lon came from
    twin_stop_id = Column(Integer, ForeignKey("stops.id"), nullable=True)   # Ernakulam <-> Vyttila
    aliases = relationship("StopAlias", back_populates="stop", cascade="all, delete-orphan")


class StopAlias(Base):
    __tablename__ = "stop_aliases"
    alias = Column(String, primary_key=True)               # normalised (see StopNormalizer.key)
    stop_id = Column(Integer, ForeignKey("stops.id"), nullable=False, index=True)
    stop = relationship("Stop", back_populates="aliases")


class Route(Base):
    __tablename__ = "routes"
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True)
    name = Column(String, nullable=False)
    direction = Column(String)
    stops = relationship("RouteStop", back_populates="route", order_by="RouteStop.seq",
                         cascade="all, delete-orphan")


class RouteStop(Base):
    __tablename__ = "route_stops"
    route_id = Column(Integer, ForeignKey("routes.id"), primary_key=True)
    seq = Column(Integer, primary_key=True)
    stop_id = Column(Integer, ForeignKey("stops.id"), nullable=False)
    offset_min_from_prev = Column(Integer, nullable=True)  # null for first stop / gap not defined
    route = relationship("Route", back_populates="stops")
    stop = relationship("Stop")


class Trip(Base):
    __tablename__ = "trips"
    id = Column(String, primary_key=True)                  # e.g. trip_003
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=True)
    operator = Column(String, nullable=False, index=True)
    bus_class = Column(String, nullable=False)
    runs_weekends = Column(Boolean, nullable=False, default=True)
    source_note = Column(String)
    origin_confirmed = Column(Boolean, nullable=False, default=True)
    # False = earlier stops are estimated back from the observed stop; the bus may really start further away
    stop_times = relationship("StopTime", back_populates="trip", order_by="StopTime.seq",
                              cascade="all, delete-orphan")


class StopTime(Base):
    __tablename__ = "stop_times"
    trip_id = Column(String, ForeignKey("trips.id"), primary_key=True)
    seq = Column(Integer, primary_key=True)
    stop_id = Column(Integer, ForeignKey("stops.id"), nullable=False)
    time = Column(String, nullable=False)                  # "HH:MM" 24h
    confidence = Column(String, nullable=False)            # observed | estimated
    trip = relationship("Trip", back_populates="stop_times")
    stop = relationship("Stop")
    __table_args__ = (UniqueConstraint("trip_id", "seq", name="uq_stop_time_trip_seq"),
                      Index("ix_stop_times_stop_trip_seq", "stop_id", "trip_id", "seq"))


class Fare(Base):
    __tablename__ = "fares"
    id = Column(Integer, primary_key=True)
    from_stop_id = Column(Integer, ForeignKey("stops.id"), nullable=False)
    to_stop_id = Column(Integer, ForeignKey("stops.id"), nullable=False)
    bus_class = Column(String, nullable=False)             # LS | FP | SF | Private | ANY
    amount = Column(Integer, nullable=False)
    __table_args__ = (UniqueConstraint("from_stop_id", "to_stop_id", "bus_class", name="uq_fare"),)
