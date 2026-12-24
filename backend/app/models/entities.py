from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    # Roles: driver | officer | dispatcher | admin
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="driver", index=True)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    district: Mapped[str | None] = mapped_column(String(80), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    vehicles: Mapped[list["Vehicle"]] = relationship("Vehicle", back_populates="driver")
    reported_incidents: Mapped[list["RoadIncident"]] = relationship("RoadIncident", back_populates="reporter")
    notifications: Mapped[list["Notification"]] = relationship("Notification", back_populates="user")


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    driver_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    registration: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(60), nullable=False, default="supply_truck")
    capacity_tons: Mapped[float] = mapped_column(Float, nullable=False, default=5.0)
    # Status: idle | active | maintenance
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="idle", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    driver: Mapped["User | None"] = relationship("User", back_populates="vehicles")
    deliveries: Mapped[list["Delivery"]] = relationship("Delivery", back_populates="vehicle")
    gps_logs: Mapped[list["GPSLog"]] = relationship("GPSLog", back_populates="vehicle")


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    source: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    destination: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    distance_km: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_minutes: Mapped[float] = mapped_column(Float, nullable=False, default=60.0)
    road_type: Mapped[str] = mapped_column(String(60), nullable=False, default="national_highway")
    # List of [lat, lng] coordinates representing route geometry
    waypoints: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    deliveries: Mapped[list["Delivery"]] = relationship("Delivery", back_populates="route")
    updates: Mapped[list["RouteUpdate"]] = relationship("RouteUpdate", back_populates="route")


class Delivery(Base):
    __tablename__ = "deliveries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    vehicle_id: Mapped[int | None] = mapped_column(ForeignKey("vehicles.id", ondelete="SET NULL"), nullable=True)
    route_id: Mapped[int | None] = mapped_column(ForeignKey("routes.id", ondelete="SET NULL"), nullable=True)
    cargo_type: Mapped[str] = mapped_column(String(120), nullable=False, default="Medical & Essential Supplies")
    priority: Mapped[str] = mapped_column(String(24), nullable=False, default="normal")
    origin_name: Mapped[str] = mapped_column(String(120), nullable=False)
    destination_name: Mapped[str] = mapped_column(String(120), nullable=False)
    origin_lat: Mapped[float] = mapped_column(Float, nullable=False)
    origin_lng: Mapped[float] = mapped_column(Float, nullable=False)
    dest_lat: Mapped[float] = mapped_column(Float, nullable=False)
    dest_lng: Mapped[float] = mapped_column(Float, nullable=False)
    # Status: pending | in_transit | delayed | delivered | cancelled
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending", index=True)
    eta_minutes: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
        nullable=False,
    )

    vehicle: Mapped["Vehicle | None"] = relationship("Vehicle", back_populates="deliveries")
    route: Mapped["Route | None"] = relationship("Route", back_populates="deliveries")


class GPSLog(Base):
    __tablename__ = "gps_logs"
    __table_args__ = (
        Index("ix_gps_logs_vehicle_recorded", "vehicle_id", "recorded_at"),
        Index("ix_gps_logs_lat_lng", "latitude", "longitude"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    speed_kmh: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    heading: Mapped[float | None] = mapped_column(Float, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    vehicle: Mapped["Vehicle"] = relationship("Vehicle", back_populates="gps_logs")


class RoadIncident(Base):
    __tablename__ = "road_incidents"
    __table_args__ = (
        Index("ix_road_incidents_lat_lng", "latitude", "longitude"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    reported_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    # Type: blocked | landslide | flooding | bridge_damage | accident | other
    type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    # Severity: low | moderate | high | critical
    severity: Mapped[str] = mapped_column(String(24), nullable=False, default="moderate", index=True)
    # Status: open | verified | resolved
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="open", index=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    location_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    district: Mapped[str | None] = mapped_column(String(80), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow,
        onupdate=utcnow,
        nullable=False,
    )

    reporter: Mapped["User | None"] = relationship("User", back_populates="reported_incidents")
    route_updates: Mapped[list["RouteUpdate"]] = relationship("RouteUpdate", back_populates="incident")


class RouteUpdate(Base):
    __tablename__ = "route_updates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    route_id: Mapped[int] = mapped_column(ForeignKey("routes.id", ondelete="CASCADE"), nullable=False, index=True)
    incident_id: Mapped[int | None] = mapped_column(
        ForeignKey("road_incidents.id", ondelete="SET NULL"),
        nullable=True,
    )
    # Status: clear | caution | blocked
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="caution")
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    route: Mapped["Route"] = relationship("Route", back_populates="updates")
    incident: Mapped["RoadIncident | None"] = relationship("RoadIncident", back_populates="route_updates")


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(24), nullable=False, default="info")
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="notifications")
