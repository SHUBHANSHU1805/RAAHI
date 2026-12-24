import io
import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_raahi.db"
os.environ["ENVIRONMENT"] = "development"

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import pytest
from fastapi.testclient import TestClient

from app.core.database import Base, SessionLocal, engine
from app.main import app
from app.seed import seed_database


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    with TestClient(app) as c:
        yield c

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    test_db = Path("test_raahi.db")
    if test_db.exists():
        test_db.unlink()


def _login(client: TestClient, email: str, password: str = "raahi123") -> dict[str, str]:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_auth_and_me(client: TestClient):
    headers = _login(client, "admin@raahi.in")
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["role"] == "admin"


def test_rbac_vehicle_creation(client: TestClient):
    driver_headers = _login(client, "driver1@raahi.in")
    denied = client.post(
        "/api/v1/vehicles",
        json={"registration": "UK-07-ZZ-0001", "vehicle_type": "supply_truck", "capacity_tons": 4.0},
        headers=driver_headers,
    )
    assert denied.status_code == 403

    admin_headers = _login(client, "admin@raahi.in")
    allowed = client.post(
        "/api/v1/vehicles",
        json={"registration": "UK-07-ZZ-0001", "vehicle_type": "supply_truck", "capacity_tons": 4.0},
        headers=admin_headers,
    )
    assert allowed.status_code == 201
    assert allowed.json()["registration"] == "UK-07-ZZ-0001"


def test_nearby_incidents_2km(client: TestClient):
    headers = _login(client, "admin@raahi.in")
    # Near Totaghati landslide (30.1325, 78.4720)
    resp = client.get(
        "/api/v1/gps/nearby-incidents",
        params={"lat": 30.1330, "lng": 78.4730, "radius_km": 2.0},
        headers=headers,
    )
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) >= 1
    assert items[0]["type"] == "landslide"
    assert items[0]["distance_km"] < 2.0


def test_incident_create_and_image_upload(client: TestClient):
    officer_headers = _login(client, "officer@raahi.in")
    created = client.post(
        "/api/v1/incidents",
        json={
            "title": "Rockfall near Kaudiyala bend",
            "type": "landslide",
            "severity": "high",
            "latitude": 30.0725,
            "longitude": 78.4980,
            "location_name": "Kaudiyala, NH-07",
            "district": "Tehri Garhwal",
            "description": "Minor rockfall partially narrowing shoulder.",
        },
        headers=officer_headers,
    )
    assert created.status_code == 201
    inc_id = created.json()["id"]

    # Minimal valid PNG header bytes for upload test
    fake_png = io.BytesIO(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
    upload = client.post(
        f"/api/v1/incidents/{inc_id}/image",
        files={"file": ("rockfall.png", fake_png, "image/png")},
        headers=officer_headers,
    )
    assert upload.status_code == 200
    assert upload.json()["image_url"].startswith("/uploads/incident_")


def test_dashboard_summary(client: TestClient):
    headers = _login(client, "admin@raahi.in")
    resp = client.get("/api/v1/dashboard/summary", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_vehicles"] >= 3
    assert data["open_incidents"] >= 3


def test_websocket_ping_pong(client: TestClient):
    with client.websocket_connect("/ws/tracking") as ws:
        ws.send_text("ping")
        assert ws.receive_text() == "pong"
