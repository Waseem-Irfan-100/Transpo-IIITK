"""
SQLAlchemy models for the TRANSPO bus-trip database.

Layers:
  - Static topology: Stop, Route, RouteStop
  - Operational data:  Operator, Trip
  - Timing:            StopTime (per-trip, per-stop observed/inferred times)
  - Reference matrix:  SegmentTime (independently-sourced leg durations,
                        used to estimate times where StopTime has no data)
"""
from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey, UniqueConstraint, create_engine
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()


class Stop(Base):
    __tablename__ = "stops"
    stop_id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    # free-text note for stops that are sub-locations of a larger town
    # (e.g. "Pala KSRTC Stand" and "Pala Kottaramattam" are both inside Pala)
    note = Column(String, nullable=True)

    route_links = relationship("RouteStop", back_populates="stop")
    stop_times = relationship("StopTime", back_populates="stop")


class Route(Base):
    __tablename__ = "routes"
    route_id = Column(String, primary_key=True)  # e.g. "route_1"
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)

    stops = relationship("RouteStop", back_populates="route", order_by="RouteStop.sequence")
    trips = relationship("Trip", back_populates="route")


class RouteStop(Base):
    __tablename__ = "route_stops"
    id = Column(Integer, primary_key=True, autoincrement=True)
    route_id = Column(String, ForeignKey("routes.route_id"), nullable=False)
    stop_id = Column(Integer, ForeignKey("stops.stop_id"), nullable=False)
    sequence = Column(Integer, nullable=False)  # 1-based order along the route

    route = relationship("Route", back_populates="stops")
    stop = relationship("Stop", back_populates="route_links")

    __table_args__ = (UniqueConstraint("route_id", "sequence"),)


class Operator(Base):
    __tablename__ = "operators"
    operator_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)

    trips = relationship("Trip", back_populates="operator")


class Trip(Base):
    __tablename__ = "trips"
    trip_id = Column(String, primary_key=True)  # e.g. "trip_006"
    route_id = Column(String, ForeignKey("routes.route_id"), nullable=False)
    operator_id = Column(Integer, ForeignKey("operators.operator_id"), nullable=False)
    direction = Column(String, nullable=True)  # observed_leg, e.g. "Nechiphuzhoor -> Pala"
    # observed_full | inferred_full | partial_unresolved
    data_confidence = Column(String, nullable=False, default="partial_unresolved")
    continues_beyond_last_stop = Column(String, nullable=True)
    raw_note = Column(String, nullable=True)

    route = relationship("Route", back_populates="trips")
    operator = relationship("Operator", back_populates="trips")
    stop_times = relationship("StopTime", back_populates="trip", order_by="StopTime.sequence")


class StopTime(Base):
    __tablename__ = "stop_times"
    id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(String, ForeignKey("trips.trip_id"), nullable=False)
    stop_id = Column(Integer, ForeignKey("stops.stop_id"), nullable=False)
    sequence = Column(Integer, nullable=False)
    departure_time = Column(String, nullable=True)  # "HH:MM", null if not known
    # observed | estimated | unknown
    time_confidence = Column(String, nullable=False, default="unknown")

    trip = relationship("Trip", back_populates="stop_times")
    stop = relationship("Stop", back_populates="stop_times")

    __table_args__ = (UniqueConstraint("trip_id", "sequence"),)


class SegmentTime(Base):
    """
    Independently-sourced leg durations (minutes) between two named points.
    Kept as free-text from/to labels rather than strict stop_id FKs, because
    some points here are sub-locations (e.g. 'Pala KSRTC Stand' vs
    'Pala Kottaramattam') or reference points (e.g. 'IIIT Kottayam Gate')
    that are finer-grained than the route-level Stop table.
    Used to estimate stop_times for trips/stops with no observed time.
    """
    __tablename__ = "segment_times"
    id = Column(Integer, primary_key=True, autoincrement=True)
    from_label = Column(String, nullable=False)
    to_label = Column(String, nullable=False)
    operator_class = Column(String, nullable=True)  # 'KSRTC', 'private', or None (generic)
    duration_minutes = Column(Integer, nullable=False)
    source_note = Column(String, nullable=True)


def get_engine(db_path="/mnt/user-data/outputs/transpo_bus.db"):
    return create_engine(f"sqlite:///{db_path}")


def init_db(engine):
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)
