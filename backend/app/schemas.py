from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime, date

class PushSubscriptionCreate(BaseModel):
    endpoint: str
    p256dh: str
    auth: str
# --- User & Auth Schemas ---
class UserCreate(BaseModel):
    full_name:        str           = Field(..., max_length=100)
    roll_number:      Optional[str] = Field(None, max_length=50)
    user_type:        Optional[str] = Field("student", max_length=20)
    password:         str           = Field(..., min_length=8, max_length=128)
    confirm_password: str           = Field(..., max_length=128)
    phone_number:     str           = Field(..., max_length=20)
    college_mail_id:  str           = Field(..., max_length=150)
    otp_code:         str           = Field(..., min_length=6, max_length=6)

class UserLogin(BaseModel):
    roll_number: str = Field(..., max_length=150)
    password:    str = Field(..., max_length=128)

class GoogleLoginRequest(BaseModel):
    credential: str

class SendOTPRequest(BaseModel):
    college_mail_id: str           = Field(..., max_length=150)
    name:            Optional[str] = Field(None, max_length=100)
    intent:          str           = Field("signup", max_length=20)


class PasswordResetRequest(BaseModel):
    college_mail_id: str = Field(..., max_length=150)
    otp_code:        str = Field(..., min_length=6, max_length=6)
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

# --- Bus Departure Schemas ---
class BusDepartureBase(BaseModel):
    time: str
    operator: str
    type: str
    bus_class: Optional[str] = None
    destination: str
    note: Optional[str] = None

class BusDepartureResponse(BusDepartureBase):
    id: int
    stop_id: str

    class Config:
        from_attributes = True

# --- Bus Stop Schemas ---
class BusStopBase(BaseModel):
    id: str
    name: str
    short_name: str
    lat: Optional[float] = None
    lon: Optional[float] = None

class BusStopResponse(BusStopBase):
    departures: List[BusDepartureResponse] = []

    class Config:
        from_attributes = True

# --- Route Schemas ---
class RouteResponse(BaseModel):
    id: int
    route_id: Optional[str] = None
    route_number: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    start_stop: Optional[str] = None
    end_stop: Optional[str] = None
    total_trips: Optional[int] = None
    directions: Optional[str] = None  # JSON string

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
    has_whatsapp:   Optional[bool] = Field(True)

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
    has_whatsapp:  Optional[bool] = Field(True)

class CabDriverCreate(CabDriverBase):
    is_verified: Optional[bool] = True

class CabDriverResponse(CabDriverBase):
    id: int
    is_verified: bool
    submitted_at: datetime

    class Config:
        from_attributes = True

# --- Admin Unified Queue Schema ---
class AdminFeedbackGroup(BaseModel):
    bus_key: str
    stop_from: str
    bus_time: str
    operator: Optional[str]
    requests: List[FeedbackResponse] = []

class AdminRequestList(BaseModel):
    feedbacks: List[FeedbackResponse] = []
    feedback_groups: List[AdminFeedbackGroup] = []
    autos:     List[AutoContactResponse] = []

# --- Bus Star Schemas ---
class BusStarToggle(BaseModel):
    bus_key:     str = Field(..., max_length=200)  # "{stop}_{time}_{operator}"
    roll_number: str = Field(..., max_length=150)
    distance_km: Optional[float] = 0.0

class BusStarResponse(BaseModel):
    bus_key:     str
    count:       int   # total stars for today
    user_voted:  bool  # whether this user already voted today

class BusStarCountMap(BaseModel):
    date:   str
    stars:  Dict[str, int]  # bus_key -> star count for today

# --- Issue Report Schemas ---
class IssueCreate(BaseModel):
    category:     str            = Field(..., max_length=50)   # 'Bug', 'Wrong Schedule', 'UI', 'Missing Route', 'Other'
    message:      str            = Field(..., max_length=1000)
    submitted_by: Optional[str] = Field(None, max_length=150)

class IssueResponse(IssueCreate):
    id: int
    status: str
    submitted_at: datetime

    class Config:
        from_attributes = True

# =============================================================================
# POOLING / COMMUNITY SECTION SCHEMAS
# =============================================================================

class PoolChatCreate(BaseModel):
    message: str = Field(..., max_length=500)

class PoolChatResponse(PoolChatCreate):
    id: int
    pool_id: int
    user_roll: str
    timestamp: datetime

    class Config:
        from_attributes = True

class PoolRequestCreate(BaseModel):
    origin: str = Field(..., max_length=100)
    destination: str = Field(..., max_length=100)
    vehicle_type: str = Field(..., max_length=50)
    people_required: int = Field(..., gt=0, le=20)
    departure_date: str = Field(..., max_length=20)
    departure_time: str = Field(..., max_length=50)
    distance_km: Optional[float] = 0.0
    total_price: Optional[float] = 0.0
    driver_phone: Optional[str] = Field(None, max_length=20)

class PoolInterestResponse(BaseModel):
    id: int
    user_roll: str
    user_name: Optional[str] = None
    user_phone: Optional[str] = None
    status: Optional[str] = "pending"
    joined_at: datetime

    class Config:
        from_attributes = True

class PoolRequestResponse(PoolRequestCreate):
    id: int
    creator: str
    creator_name: Optional[str] = None
    creator_phone: Optional[str] = None
    created_at: datetime
    is_active: bool
    interests: List[PoolInterestResponse] = []
    chats: List[PoolChatResponse] = []

    class Config:
        from_attributes = True
