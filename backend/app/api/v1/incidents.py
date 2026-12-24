import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.entities import Notification, RoadIncident, User
from app.schemas.schemas import IncidentCreate, IncidentOut, IncidentUpdate
from app.services.ws_manager import ws_manager

router = APIRouter()
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


@router.get("", response_model=list[IncidentOut])
def list_incidents(
    status_filter: str | None = None,
    severity: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(RoadIncident)
    if status_filter:
        query = query.filter(RoadIncident.status == status_filter)
    if severity:
        query = query.filter(RoadIncident.severity == severity)
    return query.order_by(RoadIncident.created_at.desc()).all()


@router.get("/{incident_id}", response_model=IncidentOut)
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    incident = db.get(RoadIncident, incident_id)
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")
    return incident


@router.post("", response_model=IncidentOut, status_code=status.HTTP_201_CREATED)
async def create_incident(
    payload: IncidentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    incident = RoadIncident(
        reported_by=current_user.id,
        **payload.model_dump(),
    )
    db.add(incident)
    db.flush()

    # Auto-notify admins and dispatchers on high/critical incidents
    if incident.severity in ("high", "critical"):
        recipients = (
            db.query(User)
            .filter(User.role.in_(["admin", "dispatcher"]))
            .all()
        )
        for recipient in recipients:
            db.add(
                Notification(
                    user_id=recipient.id,
                    title=f"{incident.severity.upper()} {incident.type}: {incident.title}",
                    message=(
                        f"Reported at {incident.location_name or f'({incident.latitude}, {incident.longitude})'} "
                        f"by {current_user.name}."
                    ),
                    severity="critical" if incident.severity == "critical" else "warning",
                )
            )

    db.commit()
    db.refresh(incident)

    await ws_manager.broadcast(
        "incident_created",
        IncidentOut.model_validate(incident).model_dump(mode="json"),
    )
    return incident


@router.post("/{incident_id}/image", response_model=IncidentOut)
async def upload_incident_image(
    incident_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    incident = db.get(RoadIncident, incident_id)
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")

    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Image exceeds {settings.MAX_UPLOAD_MB} MB limit.",
        )

    filename = f"incident_{incident_id}_{uuid.uuid4().hex[:10]}{ext}"
    dest = settings.upload_path / filename
    dest.write_bytes(content)

    incident.image_url = f"/uploads/{filename}"
    db.commit()
    db.refresh(incident)
    return incident


@router.patch("/{incident_id}", response_model=IncidentOut)
async def update_incident(
    incident_id: int,
    payload: IncidentUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "dispatcher", "officer")),
):
    incident = db.get(RoadIncident, incident_id)
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(incident, field, value)
    db.commit()
    db.refresh(incident)

    await ws_manager.broadcast(
        "incident_updated",
        IncidentOut.model_validate(incident).model_dump(mode="json"),
    )
    return incident
