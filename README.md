# RAAHI — Real-time AI Accessibility & Highway Intelligence

An intelligent logistics monitoring and route accessibility platform built to keep essential supplies moving across disrupted hill-highway corridors (seeded with the **Uttarakhand NH-07 & Tehri/Srinagar alternate corridor**).

## Monorepo Structure

```text
RAAHI/
├── backend/   # FastAPI REST API, JWT + RBAC, SQLAlchemy, WebSockets, image uploads
├── infra/     # PostGIS spatial init SQL (Docker & compose added in Phase 7)
├── web/       # React + TypeScript + Leaflet dashboard (Phase 2)
├── mobile/    # Flutter Android app for Drivers & Field Officers (Phase 3)
└── ml/        # ETA regression & Road Disruption Risk models + SHAP (Phase 6)
```

## Quick Start — Backend (Phase 1)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- Interactive Swagger docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`
- WebSocket stream: `ws://127.0.0.1:8000/ws/tracking`

### Demo Accounts (seeded automatically in dev mode, password: `raahi123`)

| Email | Role |
| --- | --- |
| `admin@raahi.in` | Admin |
| `dispatch@raahi.in` | Dispatcher |
| `officer@raahi.in` | Field Officer |
| `driver1@raahi.in` | Driver (`UK-07-GA-4021`) |
| `driver2@raahi.in` | Driver (`UK-13-TB-1189`) |

## Running Backend Tests

```powershell
cd backend
pytest -v
```
