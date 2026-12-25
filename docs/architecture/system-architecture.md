# RAAHI — System Architecture
**Problem Statement:** SIH26002 — AI-Based Smart Logistics and Accessibility Intelligence Platform for North Eastern Region (NER)  
**Organization:** Ministry of Development of North Eastern Region (MDoNER)  
**Architecture Style:** Modular Monolith (single backend service with clear internal domain boundaries)

---

## 1. High-Level Architecture

```mermaid
flowchart TB
    subgraph Clients["Client Applications"]
        M["Flutter Android App\n(DRIVER & FIELD_OFFICER)\nRiverpod · GoRouter · Dio · Drift/SQLite"]
        W["React + TypeScript Dashboard\n(ADMIN)\nMapLibre GL JS · TanStack Query · Recharts"]
    end

    subgraph API["FastAPI Modular Monolith (backend/)"]
        AUTH["Auth & RBAC\nArgon2 · JWT + Refresh Rotation"]
        REST["Versioned REST API (/api/v1)\nPydantic v2 Validation · Pagination"]
        WS["WebSocket Gateway (/ws)\nScoped Auth · Heartbeats · Events"]
        SVC["Domain Services\nDeliveries · Incidents · Alerts · Audit"]
        REPO["Repositories Layer\nSQLAlchemy 2.x · Transactions"]
        GIS["GIS & Routing Service\nPostGIS Spatial · OSRM/Valhalla · Dijkstra/A*"]
        ML_SVC["ML Inference Service\nVersioned Models · Fallback Logic"]
    end

    subgraph Data["Data & Infrastructure"]
        PG[("PostgreSQL + PostGIS\nUUID PKs · GiST Indexes · Alembic")]
        RD[("Redis\nPub/Sub · Rate Limits · Weather Cache")]
        OBJ["Object Storage\n(Incident Photos / Signed URLs)"]
    end

    subgraph External["External Providers (Abstracted)"]
        WX["Open-Meteo Weather API"]
        OSM["OpenStreetMap / Geofabrik NER"]
        RT["OSRM / Valhalla Routing"]
        FCM["Firebase Cloud Messaging"]
    end

    M <-->|"HTTPS / REST + Idempotency UUID"| REST
    M <-->|"Authenticated WSS"| WS
    W <-->|"HTTPS / REST"| REST
    W <-->|"Authenticated WSS"| WS

    REST --> AUTH
    REST --> SVC
    WS --> SVC
    SVC --> REPO
    SVC --> GIS
    SVC --> ML_SVC
    REPO --> PG
    WS <--> RD
    REST --> OBJ
    GIS --> OSM
    GIS --> RT
    SVC --> WX
    SVC --> FCM
```

---

## 2. Why a Modular Monolith?

For a solo developer building a production-oriented platform, a **modular monolith** provides the best balance:
- **Zero distributed-systems tax:** No Kubernetes, Kafka, or service-mesh overhead before the domain is proven.
- **Clear module boundaries:** `api/` → `services/` → `repositories/` → `models/`, making future extraction trivial if traffic ever demands it.
- **Shared Python runtime:** FastAPI hosts business logic and ML inference in one deployable unit while keeping `ml/` training pipelines strictly separated.

---

## 3. Component Responsibilities

| Layer | Responsibility | Key Rule |
| --- | --- | --- |
| `mobile/` (Flutter) | Driver trip tracking, Field Officer incident reporting, offline Drift/SQLite queue, push notifications | Never trust client role; attach `client_event_id` UUID to offline mutations |
| `web/` (React + TS) | Admin command center, live MapLibre map, incident verification workflow, analytics, audit logs | No duplicated business logic; no secret tokens in browser bundles |
| `backend/app/api/` | Thin HTTP/WS controllers, Pydantic v2 validation, pagination, status codes | Never expose ORM models directly |
| `backend/app/services/` | Core workflows (verification, alert deduplication, route exposure, offline sync idempotency) | Transactions wrap multi-step writes |
| `backend/app/repositories/` | Parameterized SQLAlchemy 2.x queries & PostGIS spatial lookups | No unbounded list queries |
| `ml/src/` | Reproducible ingestion, validation, feature engineering, training, evaluation, model cards | Training strictly separate from serving; no fabricated metrics |
| External Providers | Weather (`Open-Meteo`), routing (`OSRM/Valhalla`), notifications (`FCM`), object storage | Wrapped behind provider interfaces with timeouts, retries, caching, and fallbacks |

---

## 4. Communication Flows

### A. REST Request Flow
`Client → HTTPS → CORS / Rate Limit → Auth/RBAC Dependency → Pydantic Validation → Service → Repository → PostgreSQL+PostGIS → Response Schema`

### B. Real-Time WebSocket Flow
`GPS Ping / Incident Verify → DB Transaction Commit → Audit Log → Redis Pub/Sub → Scoped WS Broadcast`
- **`DRIVER`:** Receives updates only for assigned vehicle, assigned delivery, and affecting route alerts.
- **`FIELD_OFFICER`:** Receives verification/resolution updates for submitted reports and nearby sector alerts.
- **`ADMIN`:** Authorized fleet-wide stream.

Planned event taxonomy:
`vehicle.location.updated`, `vehicle.status.changed`, `incident.created`, `incident.verified`, `incident.resolved`, `delivery.status.changed`, `delivery.delayed`, `route.updated`, `notification.created`.

### C. Offline-First Synchronization Flow
1. Mobile saves draft/event locally in Drift/SQLite with a client-generated UUID (`client_event_id`) and `device_timestamp`.
2. When connectivity returns, app submits queued events to idempotent backend endpoints.
3. Backend checks `offline_sync_events.client_event_id` inside a transaction.
4. Duplicates return the original result safely (`200 OK`, no duplicate rows); new events persist with both `device_timestamp` and `received_at`.

### D. ML Integration Flow
1. Offline pipeline in `ml/` reads versioned datasets, trains models, logs metrics & baselines, exports artifacts + schema metadata.
2. Backend `MLInferenceService` loads the pinned model version **once at startup** (never per request).
3. Predictions are logged to `model_predictions` with `model_name`, `model_version`, `features_version`, and `confidence`.
4. If the ML artifact or provider is unavailable, the service degrades gracefully to a transparent baseline/heuristic fallback.

---

## 5. Repository Audit: Existing Prototype vs. Target Spec

| Area | Current Repo (`a993ca9`) | Target Master Spec (SIH26002) | Action Required (Pending Approval) |
| --- | --- | --- | --- |
| Region / Seed | Uttarakhand (`NH-07` Dehradun–Rudraprayag) | North Eastern Region (NER) | Replace seed corridor & OSM extract with NER states |
| Python | `3.13.7` | `3.11` or `3.12` | Confirm whether to keep 3.13 or install 3.12 venv for ML wheels |
| Database | SQLite fallback, integer PKs, no Alembic | PostgreSQL + PostGIS, UUID PKs, Alembic, 14 tables | Install Postgres+PostGIS (or Docker) & migrate in Phase 1 |
| Auth / Roles | `bcrypt`, single JWT, `localStorage`, 4 roles (`admin`, `dispatcher`, `officer`, `driver`) | Argon2, refresh token rotation/revocation, cookie option, 3 roles (`ADMIN`, `DRIVER`, `FIELD_OFFICER`) | Refactor in Phase 2 |
| Web Map & Deps | Leaflet + Tailwind (Mapbox `pk.` in `web/.env.local`) | MapLibre GL JS, React Router, TanStack Query, Axios, RHF, Zod, Recharts | Confirm migration from Leaflet to MapLibre in Phase 3 |
| Infra Dir | `infra/postgis_init.sql` | `infrastructure/` (`docker/`, `docker-compose.yml`, `deployment/`) | Reorganize in Phase 1/9 |
| Missing Dirs | No `mobile/`, `ml/`, `scripts/`, `.github/workflows/`, `backend/migrations/`, `repositories/`, `workers/` | Full monorepo layout per Section 20 | Create progressively per phase |
| Leftover Artifacts | `backend/uploads/incident_4_*.png` (test outputs) | Clean uploads dir | Remove after approval |

---

## 6. Key Non-Negotiable Constraints

- **No fake government integrations:** System represents simulated/pilot NER logistics unless authorized APIs are granted.
- **Verified closures only:** Unverified officer reports never automatically become confirmed road closures.
- **Scientific honesty:** Synthetic telemetry is labeled `is_synthetic = true`; no fabricated ML accuracy claims; heuristic risk index used if ground-truth labels are insufficient.
- **LLM independence:** Core logistics, tracking, routing, and alerting operate fully without any LLM API.
- **No exposed secrets:** Rotate any previously pasted `sk.` Mapbox secret token; keep only URL-restricted `pk.` tokens in gitignored `.env.local`.
