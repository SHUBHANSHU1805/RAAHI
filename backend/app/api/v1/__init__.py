from fastapi import APIRouter

from app.api.v1 import auth, dashboard, deliveries, gps, incidents, notifications, routes, users, vehicles

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(vehicles.router, prefix="/vehicles", tags=["Vehicles"])
api_router.include_router(routes.router, prefix="/routes", tags=["Routes"])
api_router.include_router(deliveries.router, prefix="/deliveries", tags=["Deliveries"])
api_router.include_router(gps.router, prefix="/gps", tags=["GPS Tracking"])
api_router.include_router(incidents.router, prefix="/incidents", tags=["Road Incidents"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
