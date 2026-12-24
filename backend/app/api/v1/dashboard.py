from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import Delivery, Notification, RoadIncident, User, Vehicle
from app.schemas.schemas import DashboardSummary

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return DashboardSummary(
        total_vehicles=db.query(Vehicle).count(),
        active_vehicles=db.query(Vehicle).filter(Vehicle.status == "active").count(),
        total_deliveries=db.query(Delivery).count(),
        in_transit_deliveries=db.query(Delivery).filter(Delivery.status == "in_transit").count(),
        delayed_deliveries=db.query(Delivery).filter(Delivery.status == "delayed").count(),
        open_incidents=db.query(RoadIncident).filter(RoadIncident.status.in_(["open", "verified"])).count(),
        critical_incidents=(
            db.query(RoadIncident)
            .filter(
                RoadIncident.status.in_(["open", "verified"]),
                RoadIncident.severity == "critical",
            )
            .count()
        ),
        unread_notifications=(
            db.query(Notification)
            .filter(Notification.user_id == current_user.id, Notification.is_read.is_(False))
            .count()
        ),
    )
