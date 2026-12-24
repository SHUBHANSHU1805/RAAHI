from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

UserRole = Literal["driver", "officer", "dispatcher", "admin"]
VehicleStatus = Literal["idle", "active", "maintenance"]
DeliveryStatus = Literal["pending", "in_transit", "delayed", "delivered", "cancelled"]
IncidentType = Literal["blocked", "landslide", "flooding", "bridge_damage", "accident", "other"]
IncidentSeverity = Literal["low", "moderate", "high", "critical"]
IncidentStatus = Literal["open", "verified", "resolved"]
RouteUpdateStatus = Literal["clear", "caution", "blocked"]


# ---------- Auth & Users ----------
class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    role: UserRole = "driver"
    phone: str | None = None
    district: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRoleUpdate(BaseModel):
    role: UserRole


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: str
    phone: str | None = None
    district: str | None = None
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Vehicles ----------
class VehicleCreate(BaseModel):
    registration: str = Field(..., min_length=4, max_length=40)
    vehicle_type: str = "supply_truck"
    capacity_tons: float = Field(5.0, gt=0)
    driver_id: int | None = None
    status: VehicleStatus = "idle"


class VehicleUpdate(BaseModel):
    driver_id: int | None = None
    vehicle_type: str | None = None
    capacity_tons: float | None = Field(None, gt=0)
    status: VehicleStatus | None = None


class VehicleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    driver_id: int | None = None
    registration: str
    vehicle_type: str
    capacity_tons: float
    status: str
    created_at: datetime


# ---------- Routes ----------
class RouteCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=160)
    source: str
    destination: str
    distance_km: float = Field(..., gt=0)
    estimated_minutes: float = Field(..., gt=0)
    road_type: str = "national_highway"
    waypoints: list[list[float]] = Field(default_factory=list)


class RouteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    source: str
    destination: str
    distance_km: float
    estimated_minutes: float
    road_type: str
    waypoints: list[list[float]]
    created_at: datetime


# ---------- Deliveries ----------
class DeliveryCreate(BaseModel):
    vehicle_id: int | None = None
    route_id: int | None = None
    cargo_type: str = "Medical & Essential Supplies"
    priority: Literal["low", "normal", "high", "emergency"] = "normal"
    origin_name: str
    destination_name: str
    origin_lat: float = Field(..., ge=-90, le=90)
    origin_lng: float = Field(..., ge=-180, le=180)
    dest_lat: float = Field(..., ge=-90, le=90)
    dest_lng: float = Field(..., ge=-180, le=180)
    eta_minutes: float | None = None
    notes: str | None = None


class DeliveryUpdate(BaseModel):
    vehicle_id: int | None = None
    route_id: int | None = None
    status: DeliveryStatus | None = None
    eta_minutes: float | None = None
    notes: str | None = None


class DeliveryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_id: int | None = None
    route_id: int | None = None
    cargo_type: str
    priority: str
    origin_name: str
    destination_name: str
    origin_lat: float
    origin_lng: float
    dest_lat: float
    dest_lng: float
    status: str
    eta_minutes: float | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime


# ---------- GPS ----------
class GPSPingCreate(BaseModel):
    vehicle_id: int
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    speed_kmh: float = Field(0.0, ge=0)
    heading: float | None = Field(None, ge=0, le=360)


class GPSLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_id: int
    latitude: float
    longitude: float
    speed_kmh: float
    heading: float | None = None
    recorded_at: datetime


class LiveVehicleLocation(BaseModel):
    vehicle_id: int
    registration: str
    vehicle_type: str
    status: str
    driver_id: int | None = None
    latitude: float
    longitude: float
    speed_kmh: float
    heading: float | None = None
    recorded_at: datetime


# ---------- Road Incidents ----------
class IncidentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=160)
    type: IncidentType
    severity: IncidentSeverity = "moderate"
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    location_name: str | None = None
    district: str | None = None
    description: str | None = None


class IncidentUpdate(BaseModel):
    severity: IncidentSeverity | None = None
    status: IncidentStatus | None = None
    description: str | None = None


class IncidentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reported_by: int | None = None
    title: str
    type: str
    severity: str
    status: str
    latitude: float
    longitude: float
    location_name: str | None = None
    district: str | None = None
    description: str | None = None
    image_url: str | None = None
    created_at: datetime
    updated_at: datetime


class NearbyIncidentOut(IncidentOut):
    distance_km: float


# ---------- Route Updates ----------
class RouteUpdateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    route_id: int
    incident_id: int | None = None
    status: str
    note: str | None = None
    updated_at: datetime


# ---------- Notifications ----------
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    message: str
    severity: str
    is_read: bool
    created_at: datetime


# ---------- Dashboard Summary ----------
class DashboardSummary(BaseModel):
    total_vehicles: int
    active_vehicles: int
    total_deliveries: int
    in_transit_deliveries: int
    delayed_deliveries: int
    open_incidents: int
    critical_incidents: int
    unread_notifications: int
