from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.entities import Route, RouteUpdate, User
from app.schemas.schemas import RouteCreate, RouteOut, RouteUpdateOut

router = APIRouter()


@router.get("", response_model=list[RouteOut])
def list_routes(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return db.query(Route).order_by(Route.id.asc()).all()


@router.post("", response_model=RouteOut, status_code=status.HTTP_201_CREATED)
def create_route(
    payload: RouteCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "dispatcher")),
):
    route = Route(**payload.model_dump())
    db.add(route)
    db.commit()
    db.refresh(route)
    return route


@router.get("/{route_id}/updates", response_model=list[RouteUpdateOut])
def get_route_updates(
    route_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if not db.get(Route, route_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Route not found.")
    return (
        db.query(RouteUpdate)
        .filter(RouteUpdate.route_id == route_id)
        .order_by(RouteUpdate.updated_at.desc())
        .all()
    )
