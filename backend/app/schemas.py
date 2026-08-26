from pydantic import BaseModel, EmailStr
from typing import Optional, List
import datetime

# --- Auth & User Schemas ---
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str  # "shipper" or "transporter"
    phone: Optional[str] = None
    company: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    phone: Optional[str] = None
    company: Optional[str] = None
    created_at: datetime.datetime

    class Config:
        from_attributes = True
        orm_mode = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# --- Shipment Schemas ---
class ShipmentCreate(BaseModel):
    origin: str
    destination: str
    cargo_type: str
    weight: float
    preferred_date: str  # YYYY-MM-DD
    pickup_window: Optional[str] = "Morning (08:00 – 12:00)"
    cargo_image: Optional[str] = None
    notes: Optional[str] = None

class ShipmentResponse(BaseModel):
    id: int
    shipper_id: int
    origin: str
    destination: str
    cargo_type: str
    weight: float
    preferred_date: str
    pickup_window: Optional[str] = None
    status: str
    cargo_image: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime.datetime
    shipper: Optional[UserResponse] = None

    class Config:
        from_attributes = True
        orm_mode = True


# --- Truck Schemas ---
class TruckCreate(BaseModel):
    truck_number: str
    capacity: float
    route_origin: str
    route_destination: str
    available_date: str  # YYYY-MM-DD

class TruckResponse(BaseModel):
    id: int
    transporter_id: int
    truck_number: str
    capacity: float
    route_origin: str
    route_destination: str
    available_date: str
    is_available: bool
    created_at: datetime.datetime
    transporter: Optional[UserResponse] = None

    class Config:
        from_attributes = True
        orm_mode = True


# --- Status History Schemas ---
class StatusHistoryResponse(BaseModel):
    id: int
    booking_id: int
    status: str
    notes: Optional[str] = None
    timestamp: datetime.datetime

    class Config:
        from_attributes = True
        orm_mode = True


# --- Booking Schemas ---
class BookingCreate(BaseModel):
    shipment_id: int
    truck_id: int
    price: Optional[float] = None

class StatusUpdate(BaseModel):
    status: str  # requested, confirmed, picked_up, in_transit, delivered, cancelled
    notes: Optional[str] = None

class LocationUpdate(BaseModel):
    current_lat: float
    current_lng: float
    current_location_name: Optional[str] = None

class BookingResponse(BaseModel):
    id: int
    shipment_id: int
    truck_id: int
    requester_id: int
    status: str
    price: Optional[float] = None
    tracking_token: Optional[str] = None
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    current_location_name: Optional[str] = None
    last_updated_gps: Optional[datetime.datetime] = None
    created_at: datetime.datetime
    updated_at: Optional[datetime.datetime] = None
    shipment: Optional[ShipmentResponse] = None
    truck: Optional[TruckResponse] = None
    history: Optional[List[StatusHistoryResponse]] = []

    class Config:
        from_attributes = True
        orm_mode = True

class TrackingResponse(BaseModel):
    tracking_token: str
    status: str
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    current_location_name: Optional[str] = None
    last_updated_gps: Optional[datetime.datetime] = None
    shipment: Optional[ShipmentResponse] = None
    truck: Optional[TruckResponse] = None
    history: Optional[List[StatusHistoryResponse]] = []

    class Config:
        from_attributes = True
        orm_mode = True


# --- Match Result Schema ---
class MatchResponse(BaseModel):
    shipment: ShipmentResponse
    truck: TruckResponse
    estimated_distance_km: int
    estimated_price_inr: float
    date_difference_days: int
