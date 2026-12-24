"""Seed RAAHI database with realistic Uttarakhand hill-highway corridor data.

Idempotent: safe to run multiple times; skips seeding if users already exist.
Demo accounts (password for all: raahi123):
  - admin@raahi.in       (admin)
  - dispatch@raahi.in    (dispatcher)
  - officer@raahi.in     (officer)
  - driver1@raahi.in     (driver)
  - driver2@raahi.in     (driver)
"""

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.entities import (
    Delivery,
    GPSLog,
    Notification,
    RoadIncident,
    Route,
    RouteUpdate,
    User,
    Vehicle,
)


def seed_database(db: Session) -> dict[str, int]:
    if db.query(User).first() is not None:
        return {"seeded": 0}

    now = datetime.now(timezone.utc)
    pw = hash_password("raahi123")

    users = [
        User(name="Aarav Rawat", email="admin@raahi.in", password_hash=pw, role="admin", phone="+91-98100-00001", district="Dehradun"),
        User(name="Meera Joshi", email="dispatch@raahi.in", password_hash=pw, role="dispatcher", phone="+91-98100-00002", district="Dehradun"),
        User(name="Vikram Bisht", email="officer@raahi.in", password_hash=pw, role="officer", phone="+91-98100-00003", district="Tehri Garhwal"),
        User(name="Ramesh Negi", email="driver1@raahi.in", password_hash=pw, role="driver", phone="+91-98100-00004", district="Rishikesh"),
        User(name="Suresh Panwar", email="driver2@raahi.in", password_hash=pw, role="driver", phone="+91-98100-00005", district="Rudraprayag"),
    ]
    db.add_all(users)
    db.flush()
    admin, dispatcher, officer, driver1, driver2 = users

    vehicles = [
        Vehicle(driver_id=driver1.id, registration="UK-07-GA-4021", vehicle_type="supply_truck", capacity_tons=6.0, status="active"),
        Vehicle(driver_id=driver2.id, registration="UK-13-TB-1189", vehicle_type="medical_van", capacity_tons=2.5, status="active"),
        Vehicle(driver_id=None, registration="UK-07-GA-9910", vehicle_type="relief_truck", capacity_tons=8.0, status="idle"),
    ]
    db.add_all(vehicles)
    db.flush()
    v1, v2, v3 = vehicles

    routes = [
        Route(
            name="NH-07: Dehradun -> Rishikesh -> Devprayag -> Rudraprayag",
            source="Dehradun",
            destination="Rudraprayag",
            distance_km=165.0,
            estimated_minutes=300.0,
            road_type="national_highway",
            waypoints=[
                [30.3165, 78.0322],
                [30.0869, 78.2676],
                [30.1460, 78.5993],
                [30.2224, 78.7834],
                [30.2844, 78.9811],
            ],
        ),
        Route(
            name="Alt Hill Route: Dehradun -> Mussoorie -> Chamba -> Tehri -> Srinagar",
            source="Dehradun",
            destination="Srinagar",
            distance_km=142.0,
            estimated_minutes=285.0,
            road_type="state_highway",
            waypoints=[
                [30.3165, 78.0322],
                [30.4598, 78.0644],
                [30.3489, 78.3960],
                [30.3806, 78.4803],
                [30.2224, 78.7834],
            ],
        ),
        Route(
            name="Plains Corridor: Haridwar -> Rishikesh",
            source="Haridwar",
            destination="Rishikesh",
            distance_km=25.0,
            estimated_minutes=45.0,
            road_type="national_highway",
            waypoints=[
                [29.9457, 78.1642],
                [30.0869, 78.2676],
            ],
        ),
    ]
    db.add_all(routes)
    db.flush()
    r1, r2, r3 = routes

    deliveries = [
        Delivery(
            vehicle_id=v1.id,
            route_id=r1.id,
            cargo_type="Essential Rations & Drinking Water",
            priority="high",
            origin_name="Dehradun Depot",
            destination_name="Rudraprayag District Hub",
            origin_lat=30.3165,
            origin_lng=78.0322,
            dest_lat=30.2844,
            dest_lng=78.9811,
            status="in_transit",
            eta_minutes=145.0,
            notes="Carry alternate route advisory past Devprayag.",
        ),
        Delivery(
            vehicle_id=v2.id,
            route_id=r2.id,
            cargo_type="Emergency Medical & Oxygen Kits",
            priority="emergency",
            origin_name="Dehradun Central Hospital",
            destination_name="Srinagar Base Hospital",
            origin_lat=30.3165,
            origin_lng=78.0322,
            dest_lat=30.2224,
            dest_lng=78.7834,
            status="delayed",
            eta_minutes=110.0,
            notes="Diverted via Chamba-Tehri due to slope slippage near Rishikesh.",
        ),
        Delivery(
            vehicle_id=v3.id,
            route_id=r3.id,
            cargo_type="Relief Tarpaulins & Solar Lanterns",
            priority="normal",
            origin_name="Haridwar Warehouse",
            destination_name="Rishikesh Transit Point",
            origin_lat=29.9457,
            origin_lng=78.1642,
            dest_lat=30.0869,
            dest_lng=78.2676,
            status="pending",
            eta_minutes=45.0,
        ),
    ]
    db.add_all(deliveries)

    gps_logs = [
        GPSLog(vehicle_id=v1.id, latitude=30.0869, longitude=78.2676, speed_kmh=38.0, heading=65.0, recorded_at=now - timedelta(minutes=25)),
        GPSLog(vehicle_id=v1.id, latitude=30.1180, longitude=78.4120, speed_kmh=32.5, heading=72.0, recorded_at=now - timedelta(minutes=10)),
        GPSLog(vehicle_id=v1.id, latitude=30.1460, longitude=78.5993, speed_kmh=28.0, heading=60.0, recorded_at=now - timedelta(minutes=2)),
        GPSLog(vehicle_id=v2.id, latitude=30.3489, longitude=78.3960, speed_kmh=34.0, heading=95.0, recorded_at=now - timedelta(minutes=15)),
        GPSLog(vehicle_id=v2.id, latitude=30.3806, longitude=78.4803, speed_kmh=26.5, heading=118.0, recorded_at=now - timedelta(minutes=3)),
    ]
    db.add_all(gps_logs)

    incidents = [
        RoadIncident(
            reported_by=officer.id,
            title="Landslide debris blocking one lane near Totaghati",
            type="landslide",
            severity="high",
            status="verified",
            latitude=30.1325,
            longitude=78.4720,
            location_name="Totaghati, NH-07",
            district="Tehri Garhwal",
            description="Heavy boulder fall after overnight rain. Single-lane clearance underway.",
        ),
        RoadIncident(
            reported_by=officer.id,
            title="Surface waterlogging on Rishikesh-Byasi stretch",
            type="flooding",
            severity="moderate",
            status="open",
            latitude=30.0980,
            longitude=78.3340,
            location_name="Byasi, NH-07",
            district="Tehri Garhwal",
            description="Drainage overflow slowing heavy vehicles to 15 km/h.",
        ),
        RoadIncident(
            reported_by=driver2.id,
            title="Culvert approach crack near Sirobagarh",
            type="bridge_damage",
            severity="critical",
            status="open",
            latitude=30.2580,
            longitude=78.8750,
            location_name="Sirobagarh",
            district="Rudraprayag",
            description="Heavy trucks advised to hold until PWD inspection completes.",
        ),
    ]
    db.add_all(incidents)
    db.flush()

    route_updates = [
        RouteUpdate(route_id=r1.id, incident_id=incidents[0].id, status="caution", note="Single-lane flow at Totaghati."),
        RouteUpdate(route_id=r1.id, incident_id=incidents[2].id, status="blocked", note="Sirobagarh culvert crack under inspection."),
        RouteUpdate(route_id=r2.id, incident_id=None, status="clear", note="Alternate hill route open for essential supply vehicles."),
    ]
    db.add_all(route_updates)

    notifications = [
        Notification(
            user_id=admin.id,
            title="Critical incident at Sirobagarh",
            message="Bridge/culvert approach crack reported near Sirobagarh on NH-07. PWD inspection requested.",
            severity="critical",
        ),
        Notification(
            user_id=dispatcher.id,
            title="Vehicle UK-07-GA-4021 approaching Totaghati",
            message="Active landslide debris reported within 15 km ahead on NH-07.",
            severity="warning",
        ),
        Notification(
            user_id=driver1.id,
            title="Route advisory: NH-07",
            message="Proceed with caution at Totaghati (single-lane traffic) and await update on Sirobagarh.",
            severity="warning",
        ),
    ]
    db.add_all(notifications)
    db.commit()

    return {
        "seeded": 1,
        "users": len(users),
        "vehicles": len(vehicles),
        "routes": len(routes),
        "deliveries": len(deliveries),
        "incidents": len(incidents),
    }


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        result = seed_database(db)
        print("RAAHI seed result:", result)
    finally:
        db.close()


if __name__ == "__main__":
    main()
