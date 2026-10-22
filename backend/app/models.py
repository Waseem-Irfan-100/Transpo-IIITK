from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Date, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    college_mail_id = Column(String, unique=True, index=True, nullable=False)  # primary identifier (email)
    password = Column(String)                              # hashed password
    full_name = Column(String)
    phone_number = Column(String, nullable=True)
    score = Column(Integer, default=0)                     # Community points earned from verified corrections
    is_admin = Column(Boolean, default=False)
    user_type = Column(String, default="student")          # 'student', 'staff', 'guest'
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    push_subscriptions = relationship("PushSubscription", back_populates="user", cascade="all, delete-orphan")


class PushSubscription(Base):
    __tablename__ = "push_subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String, ForeignKey("users.college_mail_id"))
    endpoint = Column(String, unique=True, index=True)
    p256dh = Column(String)
    auth = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="push_subscriptions")


class Feedback(Base):
    """User-submitted timing correction for a specific bus departure."""
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    stop_from = Column(String, index=True)
    bus_time = Column(String, index=True)
    operator = Column(String, nullable=True)
    comment = Column(String)
    submitted_by = Column(String, nullable=True)  # stores user email
    is_verified = Column(Boolean, default=False)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())


class AutoContact(Base):
    __tablename__ = "auto_contacts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String, index=True)
    stand_location = Column(String, index=True)
    submitted_by = Column(String, nullable=True)  # stores user email
    is_verified = Column(Boolean, default=False)
    has_whatsapp = Column(Boolean, default=True)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())


class CabDriver(Base):
    __tablename__ = "cab_drivers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String, index=True)
    vehicle_type = Column(String)
    base_location = Column(String)
    notes = Column(String, nullable=True)
    is_verified = Column(Boolean, default=True)
    has_whatsapp = Column(Boolean, default=True)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())


class BusStar(Base):
    """
    Community reliability vote for a specific bus departure.
    Each user can vote once per bus_key per calendar day.
    bus_key format: "{stop}_{time}_{operator}"
    Stars reset daily - queries are always filtered by star_date = today.
    """
    __tablename__ = "bus_stars"

    id = Column(Integer, primary_key=True, index=True)
    bus_key = Column(String, index=True)        # e.g. "nechiphuzhoor_08:35_st. rocky's"
    user_email = Column(String, index=True)     # voter's email
    star_date = Column(Date, index=True)        # date of vote (daily reset)
    starred_at = Column(DateTime(timezone=True), server_default=func.now())


class IssueReport(Base):
    """General user-submitted issue or feedback about the Transpo app."""
    __tablename__ = "issue_reports"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)       # 'Bug', 'Wrong Schedule', 'UI', 'Missing Route', 'Other'
    message = Column(String)
    submitted_by = Column(String, nullable=True) # user email (nullable for guests)
    status = Column(String, default="open")      # 'open', 'in_review', 'resolved'
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())


# =============================================================================
# POOLING / COMMUNITY SECTION
# =============================================================================

class PoolRequest(Base):
    __tablename__ = "pool_requests"

    id = Column(Integer, primary_key=True, index=True)
    creator = Column(String, index=True)  # user email
    origin = Column(String, index=True)
    destination = Column(String, index=True)
    vehicle_type = Column(String)  # Auto, Cab
    people_required = Column(Integer)
    departure_date = Column(String)
    departure_time = Column(String)
    distance_km = Column(Float, default=0.0)
    total_price = Column(Float, default=0.0)
    driver_phone = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)

    interests = relationship("PoolInterest", backref="pool", cascade="all, delete-orphan")
    chats = relationship("PoolChat", backref="pool", cascade="all, delete-orphan")


class PoolInterest(Base):
    __tablename__ = "pool_interests"

    id = Column(Integer, primary_key=True, index=True)
    pool_id = Column(Integer, ForeignKey("pool_requests.id"))
    user_email = Column(String, index=True)  # was user_roll
    status = Column(String, default="pending")  # pending, accepted, rejected
    joined_at = Column(DateTime(timezone=True), server_default=func.now())


class PoolChat(Base):
    __tablename__ = "pool_chats"

    id = Column(Integer, primary_key=True, index=True)
    pool_id = Column(Integer, ForeignKey("pool_requests.id"))
    user_email = Column(String)  # was user_roll
    message = Column(String)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())


class TripReward(Base):
    __tablename__ = "trip_rewards"

    id = Column(Integer, primary_key=True, index=True)
    pool_id = Column(Integer, ForeignKey("pool_requests.id"), nullable=True)
    user_email = Column(String, index=True)  # was user_roll
    mode = Column(String)  # "shared_auto", "shared_cab", "bus"
    baseline_mode = Column(String)  # e.g., "solo_auto"
    baseline_distance = Column(Float)
    actual_route_distance = Column(Float)
    vehicle_type = Column(String)
    fuel_type = Column(String)
    mileage = Column(Float)
    occupancy = Column(Integer)
    baseline_co2_g = Column(Float)
    actual_co2_g = Column(Float)
    co2_saved_g = Column(Float)
    points_awarded = Column(Integer)
    awarded_at = Column(DateTime(timezone=True), server_default=func.now())
