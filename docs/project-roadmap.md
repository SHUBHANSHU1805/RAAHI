# RAAHI — Project Roadmap & Milestone Plan (SIH26002)

> **Rule:** One milestone at a time. Each phase ends with passing tests, updated documentation, and explicit review before starting the next phase.

| Phase | Milestone | Key Tasks | Deliverable | Status |
| --- | --- | --- | --- | --- |
| **Phase 0** | Repository & Requirements Audit | Inspect repo & env; document architecture, functional/non-functional requirements, 14-table PostGIS ERD, NER dataset strategy, setup guide | `docs/architecture/`, `docs/database/`, `docs/requirements/`, `docs/datasets/`, `docs/development/`, `docs/project-roadmap.md` | **Complete (awaiting review)** |
| **Phase 1** | Backend Foundation (PostGIS) | Upgrade structure (`repositories/`, `db/`, `workers/`); Docker Compose (`postgres+postgis`, `redis`); SQLAlchemy 2.x + Alembic; structured JSON logging; `/health` + `/ready`; Pytest DB fixture | Running FastAPI backend connected to PostgreSQL + PostGIS with working Alembic migrations | Pending approval |
| **Phase 2** | Auth & Core Database Modules | Argon2 hashing; JWT + refresh token rotation/revocation; rate limits; 3 roles (`ADMIN`, `DRIVER`, `FIELD_OFFICER`); UUID schemas; 14-table CRUD + pagination + audit logs | Verified backend with full RBAC & permission tests | Pending |
| **Phase 3** | Web Dashboard (NER) | Align `web/` to MapLibre GL JS (pending approval), React Router, TanStack Query, Axios, RHF, Zod, Recharts; all command-center pages + filters + loading/error/empty states | Responsive admin dashboard connected to Phase 2 backend | Pending |
| **Phase 4** | Flutter Android App | Riverpod + GoRouter + Dio + Geolocator + Secure Storage + Drift/SQLite; Driver trip lifecycle; Field Officer incident reporting + photo; offline queue & idempotent sync | Working Android APK tested on emulator/device | Pending |
| **Phase 5** | Real-Time System | Authenticated WebSockets, Redis Pub/Sub, scoped broadcasting, heartbeats, reconnects, deduplicated notifications & FCM hook | End-to-end live GPS + incident verification updates | Pending |
| **Phase 6** | GIS & Routing Engine | Geofabrik NER `.osm.pbf` ingestion; PostGIS spatial queries; OSRM/Valhalla dev integration; Dijkstra/A\* experiments; route exposure & verified-closure exclusion | Working route planner with primary & alternative routes | Pending |
| **Phase 7** | Data Engineering & ML | Manifest & preprocessing pipeline; synthetic NER telemetry along real OSM geometry (`is_synthetic=true`); ETA baseline + XGBoost; transparent risk index (or ML if labels justify); model serving + logging | Reproducible ML pipeline + honest evaluation reports | Pending |
| **Phase 8** | Advanced Intelligence *(Optional)* | Incident image classification (human-in-the-loop), weather-driven risk indicators, SHAP explainability, authorized-tool GenAI assistant | Optional AI features with zero impact on core reliability | Pending |
| **Phase 9** | Production Hardening | Full E2E tests (13-step workflow), security audit, backup/restore test, Docker prod compose, GitHub Actions CI/CD, deployment & demo prep | Publicly accessible, documented, portfolio-ready product | Pending |

---

## Testing Strategy Across Phases
- **Backend:** Pytest (unit, API, auth/RBAC matrix, PostGIS spatial, offline idempotency, upload validation)
- **Web:** Component tests, API integration, Zod validation, auth flow
- **Mobile:** Unit, widget, offline sync queue, permission-denial handling
- **ML:** Data schema tests, preprocessing tests, temporal/spatial leakage checks, reproducibility checks
- **System E2E:** Full 13-step workflow from vehicle creation → trip start → live GPS → officer report → admin verify → alert → reroute → ETA recalc → delivery complete

---

## Key Technical Risks & Mitigations

| Risk | Mitigation |
| --- | --- |
| Missing Docker / Postgres+PostGIS locally | Install Docker Desktop (WSL2) before Phase 1 so local matches production |
| Python 3.13 wheel incompatibilities in ML/GIS | Use Python 3.11/3.12 virtualenv for `ml/` (and optionally `backend/`) |
| Public OSM/OSRM tile & routing limits | Never rely on public demos for production; self-host regional NER extracts later |
| Presence-only landslide data | Do not fake negative labels; deploy transparent heuristic risk index with clear sources |
| Android background GPS throttling | Clear user explanation, configurable intervals, realistic battery expectations, offline queue |
| Secret exposure (`sk.` Mapbox token) | Revoke immediately; keep only URL-restricted `pk.` token in gitignored `.env.local` |
