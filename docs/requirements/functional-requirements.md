# RAAHI — Functional & Non-Functional Requirements
**Problem Statement:** SIH26002 (MDoNER) — Smart Logistics & Accessibility Intelligence for North Eastern Region (NER)

---

## 1. User Roles

| Role | Primary Platform | Access Scope |
| --- | --- | --- |
| `ADMIN` | Web Dashboard | Full fleet visibility, user/vehicle/delivery management, incident verification/rejection/resolution, analytics, audit logs, system settings |
| `DRIVER` | Flutter Android App | Assigned vehicle & deliveries only; trip start/pause/resume/complete; GPS transmission during active trips; route alerts; offline event queue |
| `FIELD_OFFICER` | Flutter Android App | Geo-tagged road incident reporting with photo upload; manual pin correction; offline submission & sync; track report verification status |

> [!NOTE]
> The earlier prototype included a separate `dispatcher` role. Under the Master Specification, the initial release uses the three core roles above (`ADMIN`, `DRIVER`, `FIELD_OFFICER`). Confirm whether to fold dispatcher permissions into `ADMIN`.

---

## 2. Functional Requirements

### FR-A: Authentication & Authorization
- **FR-A1:** Users can register (default non-privileged role; backend never trusts client-supplied role), log in, refresh tokens, and log out.
- **FR-A2:** Passwords hashed with **Argon2**; JWT access tokens paired with rotated, revocable refresh tokens.
- **FR-A3:** Backend enforces role and ownership checks on every endpoint (e.g., drivers cannot read other drivers' deliveries or GPS logs).
- **FR-A4:** Authentication endpoints apply rate limiting; inactive users are blocked from authenticating or refreshing tokens.

### FR-B: Driver Operations (Mobile)
- **FR-B1:** View profile, assigned vehicle, active delivery (cargo, priority, origin, destination), and trip history.
- **FR-B2:** Lifecycle transitions: `start → pause → resume → complete` delivery with timestamped `delivery_events`.
- **FR-B3:** Capture and transmit GPS coordinates (lat, lng, speed, accuracy, `device_timestamp`) during **active authorized trips only**.
- **FR-B4:** Receive route disruption alerts, weather advisories, and alternate route notifications.
- **FR-B5:** Queue offline delivery status updates and GPS batches in local Drift/SQLite storage; sync automatically with `client_event_id` idempotency.

### FR-C: Field Officer Operations (Mobile)
- **FR-C1:** Submit geo-tagged incident reports with category (`LANDSLIDE`, `FLOOD`, `ROAD_DAMAGE`, `BRIDGE_DAMAGE`, `ROAD_BLOCKAGE`, `TRAFFIC_CONGESTION`, `OTHER`), severity (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), description, and optional photo.
- **FR-C2:** Support GPS capture + manual coordinate adjustment + offline draft/queue submission.
- **FR-C3:** View verification workflow status (`REPORTED → UNDER_REVIEW → VERIFIED / REJECTED → RESOLVED`) and receive notifications on status changes.

### FR-D: Admin Command Center (Web)
- **FR-D1:** Pages: Login, Overview KPIs, Live Fleet Map, Vehicles, Drivers, Field Officers, Deliveries, Incidents, Route Planning, Road Accessibility Map, Weather Monitoring, Risk Analytics, Notification Center, User Admin, Audit Logs, System Settings.
- **FR-D2:** Filterable by state, district, date range, incident category, severity, vehicle status, and delivery status.
- **FR-D3:** Explicit incident verification workflow — **only `VERIFIED` closures restrict route planning**; unverified reports appear as *uncertain hazards*.
- **FR-D4:** Every important administrative action writes an immutable record to `audit_logs`.

### FR-E: GIS, Routing & Weather
- **FR-E1:** Validate coordinates, compute distances, match incidents to routes, and calculate route exposure in PostGIS.
- **FR-E2:** Calculate primary and alternate routes (OSRM/Valhalla for road-network scale; Dijkstra/A\* for controlled graph experiments).
- **FR-E3:** Ingest Open-Meteo historical/forecast weather with spatial + temporal caching, retries, and `source`/`fetched_at` metadata.

### FR-F: Intelligence & Analytics
- **FR-F1:** Delivery ETA prediction (baseline vs. regression/XGBoost) with `model_version`, `features_version`, and logged predictions.
- **FR-F2:** Road disruption risk index / ML classifier displaying factors, data freshness, and limitations.
- **FR-F3:** Optional incident image classification (transfer learning) strictly as human-in-the-loop assistance.
- **FR-F4:** Optional GenAI logistics assistant backed by authorized parameterized backend tools (no arbitrary SQL; system works fully without LLM).

---

## 3. Non-Functional Requirements

| Category | Requirement |
| --- | --- |
| Security | Argon2 hashing, JWT + refresh rotation, RBAC + ownership checks, rate limits, CORS allowlist, validated image uploads (type + size), no stack traces in responses, no secrets in code |
| Privacy | GPS collected only on active authorized trips; configurable GPS retention policy; consent explanation in mobile app; PII excluded from logs |
| Reliability | Transactional multi-step writes, idempotent offline sync (`client_event_id`), graceful degradation when weather/ML/routing APIs fail |
| Performance | Paginated list APIs (no unbounded queries), GiST spatial indexes on PostGIS columns, Redis caching for weather and hot state, single-load ML models |
| Observability | Structured JSON logs, `/health` and readiness probes, audit trail for admin mutations |
| Transparency | Explicit `is_synthetic` flag on simulated telemetry; OSM ODbL attribution; source & timestamp on every weather and risk indicator |

---

## 4. Core User Stories

1. As an **ADMIN**, I want to verify or reject a reported landslide before it closes a highway on the route planner, so false alarms don't halt essential supplies.
2. As an **ADMIN**, I want to see which active deliveries are exposed to verified closures or heavy rainfall, so I can reroute medicine/food shipments proactively.
3. As a **DRIVER**, I want to start a trip and have my location, route status, and disruption alerts update automatically—even across spotty mountain networks.
4. As a **FIELD_OFFICER**, I want to snap a photo and log a damaged bridge offline in a low-signal valley, knowing it will sync exactly once when connectivity returns.

---

## 5. End-to-End Critical Workflow (Acceptance Trace)

1. `ADMIN` creates vehicle → assigns `DRIVER` → creates `DELIVERY`.
2. `DRIVER` logs in → sees assigned delivery → starts trip.
3. GPS pings persist in `gps_logs` → authorized live position appears on `ADMIN` MapLibre map via WebSocket.
4. `FIELD_OFFICER` submits geo-tagged `LANDSLIDE` report (with photo, possibly offline → synced without duplicates).
5. `ADMIN` verifies the incident (`verification_status = VERIFIED`) → `audit_logs` records action.
6. Affected `DELIVERY` receives alert (`notification.created` + WS + optional push).
7. Route planner evaluates alternate routes excluding the verified closure.
8. ETA model recalculates remaining duration (logged in `model_predictions`).
9. `DRIVER` completes delivery → final timeline (`delivery_events`) visible in dashboard.
