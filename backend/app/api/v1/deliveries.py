from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.entities import Delivery, Route, User, Vehicle
from app.schemas.schemas import DeliveryCreate, DeliveryOut, DeliveryUpdate

router = APIRouter()


@router.get("", response_model=list[DeliveryOut])
def list_deliveries(
    status_filter: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Delivery)
    if status_filter:
        query = query.filter(Delivery.status == status_filter)
    # Drivers only see deliveries assigned to their own vehicles
    if current_user.role == "driver":
        vehicle_ids = [v.id for v in db.query(Vehicle).filter(Vehicle.driver_id == current_user.id).all()]
        query = query.filter(Delivery.vehicle_id.in_(vehicle_ids)) if vehicle_ids else query.filter(False)
    return query.order_by(Delivery.created_at.desc()).all()


@router.get("/{delivery_id}", response_model=DeliveryOut)
def get_delivery(
    delivery_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    delivery = db.get(Delivery, delivery_id)
    if not delivery:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery not found.")
    return delivery


@router.post("", response_model=DeliveryOut, status_code=status.HTTP_201_CREATED)
def create_delivery(
    payload: DeliveryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "dispatcher")),
):
    if payload.vehicle_id is not None and not db.get(Vehicle, payload.vehicle_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")
    if payload.route_id is not None and not db.get(Route, payload.route_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Route not found.")
    delivery = Delivery(**payload.model_dump())
    db.add(delivery)
    db.commit()
    db.refresh(delivery)
    return delivery


@router.patch("/{delivery_id}", response_model=DeliveryOut)
def update_delivery(
    delivery_id: int,
    payload: DeliveryUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "dispatcher", "driver")),
):
    delivery = db.get(Delivery, delivery_id)
    if not delivery:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(delivery, field, value)
    db.commit()
    db.refresh(delivery)
    return delivery
