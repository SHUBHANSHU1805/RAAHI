# RAAHI — Local Development Setup Guide

## 1. Environment Audit Results (Verified 2026-12-25)

| Prerequisite | Status | Path / Version | Notes |
| --- | --- | --- | --- |
| Python | Installed | `Python 3.13.7` (`C:\Users\Acer\AppData\Local\Programs\Python\Python313\python.exe`) | Spec recommends `3.11` or `3.12` for smoother ML/geospatial wheels |
| Node.js / npm | Installed | `v22.20.0` (`C:\Program Files\nodejs\node.exe`) | Ready for `web/` |
| Flutter / Dart | Installed | `3.35.7` (`C:\flutter_windows_3.35.7-stable\flutter\bin\flutter.bat`) | Ready for `mobile/` |
| Git | Installed | `2.51.0.windows.2` | 5 commits present |
| Docker / Compose | **Missing** | `NOT FOUND` | Needed for local PostGIS + Redis stack via Compose |
| PostgreSQL (`psql`) | **Missing** | `NOT FOUND` | Needed if running Postgres + PostGIS natively instead of Docker |
| Redis | **Not verified** | Not installed locally | Provided easily via Docker Compose in Phase 1 |

---

## 2. Commands to Verify Prerequisites

```powershell
python --version
node --version
npm --version
flutter doctor -v
git --version
docker --version
psql --version
```

---

## 3. Recommended Local Setup for Phase 1

**Option A (Recommended): Install Docker Desktop (Windows / WSL2)**
- Gives you reproducible **PostgreSQL 16 + PostGIS 3.4** and **Redis 7** with zero native Windows installer headaches.
- After installing Docker Desktop, verify:
  ```powershell
  docker --version
  docker compose version
  ```

**Option B: Native Windows Installation**
- Install PostgreSQL 16 + PostGIS Bundle via Stack Builder.
- Run Redis via WSL2 or Memurai (or cloud dev Redis).

**Optional: Install Python 3.12 alongside 3.13**
- Recommended before **Phase 7 (Data Engineering & ML)** because packages like `pyrosm`, `torch`, `rasterio`, and `shap` publish prebuilt wheels for 3.11/3.12 first.

---

## 4. Running the Existing Prototype (Before Phase 1 Refactor)

### Backend (`backend/`)
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload
```
Tests:
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
*(Current prototype uses SQLite fallback `raahi.db` and serves Swagger at `http://127.0.0.1:8000/docs`.)*

### Web Dashboard (`web/`)
```powershell
cd web
npm run dev
```
*(Runs at `http://localhost:5173`. Add your URL-restricted `pk.` Mapbox token to `web/.env.local` — never commit tokens or use `sk.` secret tokens in frontend code.)*

---

## 5. Security Checklist Before Phase 1
- [ ] Revoke/rotate the `sk.` Mapbox secret token previously pasted in chat.
- [ ] Confirm `web/.env.local` contains only a URL-restricted `pk.` public token (already gitignored).
- [ ] Never commit `.env`, `*.db`, raw datasets (`ml/data/raw/`), or trained binaries (`*.pkl`, `*.joblib`).
