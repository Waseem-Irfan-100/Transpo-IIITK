from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# --- User & Auth Schemas ---
class UserCreate(BaseModel):
    full_name:        str           = Field(..., max_length=100)
    roll_number:      Optional[str] = Field(None, max_length=50)
    user_type:        Optional[str] = Field("student", max_length=20)
    password:         str           = Field(..., min_length=8, max_length=128)
    confirm_password: str           = Field(..., max_length=128)
    phone_number:     str           = Field(..., max_length=20)
    college_mail_id:  str           = Field(..., max_length=150)
    otp_code:         str           = Field(..., min_length=6, max_length=6)  # Server-issued 6-digit OTP

class UserLogin(BaseModel):
    roll_number: str = Field(..., max_length=150)
    password:    str = Field(..., max_length=128)

class SendOTPRequest(BaseModel):
    college_mail_id: str           = Field(..., max_length=150)
    name:            Optional[str] = Field(None, max_length=100)
    # OTP is generated SERVER-SIDE — clients must NOT send a code

class PasswordResetRequest(BaseModel):
    college_mail_id: str = Field(..., max_length=150)
    otp_code:        str = Field(..., min_length=6, max_length=6)  # Server-issued 6-digit OTP
    new_password:    str = Field(..., min_length=8, max_length=128)

class UserResponse(BaseModel):
    id: int
    roll_number: str
    full_name: str
    phone_number: Optional[str] = None
    college_mail_id: Optional[str] = None
    score: int
    is_admin: bool
    user_type: str
    created_at: Optional[datetime] = None
    token: Optional[str] = None

    class Config:
        from_attributes = True

# --- Schedule Schemas ---
class ScheduleBase(BaseModel):
    stop_name:    str = Field(..., max_length=100)
    arrival_time: str = Field(..., max_length=10)

class ScheduleCreate(ScheduleBase):
    pass

class Schedule(ScheduleBase):
    id: int
    route_id: int

    class Config:
        from_attributes = True

# --- Route Schemas ---
class RouteBase(BaseModel):
    name:         str = Field(..., max_length=100)
    route_number: str = Field(..., max_length=20)

class RouteCreate(RouteBase):
    pass

class Route(RouteBase):
    id: int
    schedules: List[Schedule] = []

    class Config:
        from_attributes = True

# --- Feedback Schemas ---
class FeedbackCreate(BaseModel):
    stop_from:    str            = Field(..., max_length=100)
    bus_time:     str            = Field(..., max_length=10)
    operator:     Optional[str] = Field(None, max_length=100)
    comment:      str            = Field(..., max_length=500)
    submitted_by: Optional[str] = Field(None, max_length=150)

class FeedbackResponse(FeedbackCreate):
    id: int
    is_verified: bool
    submitted_at: datetime

    class Config:
        from_attributes = True

# --- Auto Contact Schemas ---
class AutoContactBase(BaseModel):
    name:           str            = Field(..., max_length=100)
    phone:          str            = Field(..., max_length=20)
    stand_location: str            = Field(..., max_length=100)
    submitted_by:   Optional[str] = Field(None, max_length=150)

class AutoContactCreate(AutoContactBase):
    is_verified: Optional[bool] = False

class AutoContactResponse(AutoContactBase):
    id: int
    is_verified: bool
    submitted_at: datetime

    class Config:
        from_attributes = True

# --- Cab Driver Schemas ---
class CabDriverBase(BaseModel):
    name:          str            = Field(..., max_length=100)
    phone:         str            = Field(..., max_length=20)
    vehicle_type:  str            = Field(..., max_length=50)
    base_location: str            = Field(..., max_length=100)
    notes:         Optional[str] = Field(None, max_length=300)

class CabDriverCreate(CabDriverBase):
    is_verified: Optional[bool] = True

class CabDriverResponse(CabDriverBase):
    id: int
    is_verified: bool
    submitted_at: datetime

    class Config:
        from_attributes = True

# --- Admin Unified Queue Schema ---
class AdminRequestList(BaseModel):
    feedbacks: List[FeedbackResponse] = []
    autos:     List[AutoContactResponse] = []
