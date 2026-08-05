from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    roll_number = Column(String, unique=True, index=True)  # e.g. "2023bcs0100" or email for staff
    password = Column(String)                              # hashed password
    full_name = Column(String)
    phone_number = Column(String, nullable=True)
    college_mail_id = Column(String, nullable=True)
    score = Column(Integer, default=0)                     # Community points earned from verified corrections
    is_admin = Column(Boolean, default=False)
    user_type = Column(String, default="student")          # 'student', 'staff', 'guest'
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Route(Base):
    __tablename__ = "routes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)          # e.g., "Downtown Express"
    route_number = Column(String, index=True)  # e.g., "Route 101"

    # One route can have many scheduled stops
    schedules = relationship("Schedule", back_populates="route")


class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)
    stop_name = Column(String, index=True)     # e.g., "Central Station"
    arrival_time = Column(String)              # e.g., "08:30 AM"
    route_id = Column(Integer, ForeignKey("routes.id"))

    route = relationship("Route", back_populates="schedules")


class Feedback(Base):
    """User-submitted timing correction for a specific bus departure."""
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    stop_from = Column(String, index=True)     # e.g., "Nechipuzhoor"
    bus_time = Column(String, index=True)      # e.g., "08:35"
    operator = Column(String, nullable=True)   # e.g., "St. Rocky's"
    comment = Column(String)                   # free-text correction note
    submitted_by = Column(String, nullable=True) # roll number of submitting user
    is_verified = Column(Boolean, default=False) # whether admin has reviewed & rewarded
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())


class AutoContact(Base):
    __tablename__ = "auto_contacts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String, index=True)
    stand_location = Column(String, index=True)  # e.g., "Nechipuzhoor", "Valavoor", "IIIT Gate"
    submitted_by = Column(String, nullable=True) # roll number of submitting user
    is_verified = Column(Boolean, default=False)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())


class CabDriver(Base):
    __tablename__ = "cab_drivers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String, index=True)
    vehicle_type = Column(String)               # e.g., "Sedan", "Innova 7-Seater", "Traveller"
    base_location = Column(String)
    notes = Column(String, nullable=True)       # e.g., "Available 24/7 for Airport & Rly Station"
    is_verified = Column(Boolean, default=True)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
