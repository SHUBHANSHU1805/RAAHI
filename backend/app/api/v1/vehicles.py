from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.entities import User, Vehicle
from app.schemas.schemas import VehicleCreate, VehicleOut, VehicleUpdate

router = APIRouter()


@router.get("", response_model=list[VehicleOut])
def list_vehicles(
    status_filter: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Vehicle)
    if status_filter:
        query = query.filter(Vehicle.status == status_filter)
    return query.order_by(Vehicle.id.asc()).all()


@router.get("/{vehicle_id}", response_model=VehicleOut)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    vehicle = db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    return vehicle


@router.post("", response_model=VehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(
    payload: VehicleCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "dispatcher")),
):
    existing = db.query(Vehicle).filter(Vehicle.registration == payload.registration.upper()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Vehicle registration already exists.",
        )
    if payload.driver_id is not None and not db.get(User, payload.driver_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver user not found.")
    vehicle = Vehicle(
        registration=payload.registration.upper().strip(),
        vehicle_type=payload.vehicle_type,
        capacity_tons=payload.capacity_tons,
        driver_id=payload.driver_id,
        status=payload.status,
    )
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.patch("/{vehicle_id}", response_model=VehicleOut)
def update_vehicle(
    vehicle_id: int,
    payload: VehicleUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "dispatcher")),
):
    vehicle = db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        if field == "driver_id" and value is not None and not db.get(User, value):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Driver user not found.")
        setattr(vehicle, field, value)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
):
    vehicle = db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    db.delete(vehicle)
    db.commit()
