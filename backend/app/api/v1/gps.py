from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.geo import bounding_box, haversine_km
from app.core.security import get_current_user
from app.models.entities import GPSLog, RoadIncident, User, Vehicle
from app.schemas.schemas import (
    GPSLogOut,
    GPSPingCreate,
    IncidentOut,
    LiveVehicleLocation,
    NearbyIncidentOut,
)
from app.services.ws_manager import ws_manager

router = APIRouter()


@router.post("/ping", response_model=GPSLogOut, status_code=status.HTTP_201_CREATED)
async def ping_gps(
    payload: GPSPingCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    vehicle = db.get(Vehicle, payload.vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    log = GPSLog(**payload.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)

    await ws_manager.broadcast(
        "gps_update",
        {
            "vehicle_id": vehicle.id,
            "registration": vehicle.registration,
            "latitude": log.latitude,
            "longitude": log.longitude,
            "speed_kmh": log.speed_kmh,
            "heading": log.heading,
            "recorded_at": log.recorded_at.isoformat(),
        },
    )
    return log


@router.get("/live", response_model=list[LiveVehicleLocation])
def get_live_locations(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    vehicles = db.query(Vehicle).all()
    results: list[LiveVehicleLocation] = []
    for v in vehicles:
        latest = (
            db.query(GPSLog)
            .filter(GPSLog.vehicle_id == v.id)
            .order_by(desc(GPSLog.recorded_at))
            .first()
        )
        if latest:
            results.append(
                LiveVehicleLocation(
                    vehicle_id=v.id,
                    registration=v.registration,
                    vehicle_type=v.vehicle_type,
                    status=v.status,
                    driver_id=v.driver_id,
                    latitude=latest.latitude,
                    longitude=latest.longitude,
                    speed_kmh=latest.speed_kmh,
                    heading=latest.heading,
                    recorded_at=latest.recorded_at,
                )
            )
    return results


@router.get("/nearby-incidents", response_model=list[NearbyIncidentOut])
def get_nearby_incidents(
    lat: float = Query(..., ge=-90, le=90),
    lng: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(2.0, gt=0, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Find open/verified road incidents within radius_km (default 2 km).

    Uses bounding-box pre-filter + Haversine in SQLite dev mode; mirrors
    PostGIS ST_DWithin(geom, ST_MakePoint(lng, lat)::geography, radius_m).
    """
    min_lat, max_lat, min_lng, max_lng = bounding_box(lat, lng, radius_km)
    candidates = (
        db.query(RoadIncident)
        .filter(
            RoadIncident.status.in_(["open", "verified"]),
            RoadIncident.latitude.between(min_lat, max_lat),
            RoadIncident.longitude.between(min_lng, max_lng),
        )
        .all()
    )
    nearby: list[NearbyIncidentOut] = []
    for inc in candidates:
        dist = haversine_km(lat, lng, inc.latitude, inc.longitude)
        if dist <= radius_km:
            data = IncidentOut.model_validate(inc).model_dump()
            data["distance_km"] = round(dist, 3)
            nearby.append(NearbyIncidentOut(**data))
    nearby.sort(key=lambda item: item.distance_km)
    return nearby
