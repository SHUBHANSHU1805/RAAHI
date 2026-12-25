# RAAHI — Database Architecture & ER Diagram
**Database Engine:** PostgreSQL 16+ with PostGIS 3.x  
**Primary Keys:** `UUID` (v4/v7) across all entities  
**Timestamps:** `TIMESTAMPTZ` (timezone-aware UTC)  
**Migrations:** Alembic (`backend/migrations/`)

---

## 1. Entity-Relationship Diagram (14 Core Tables)

```mermaid
erDiagram
    USERS ||--o{ VEHICLES : drives
    USERS ||--o{ ROAD_INCIDENTS : reports
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ DELIVERY_EVENTS : creates
    USERS ||--o{ AUDIT_LOGS : performs
    USERS ||--o{ OFFLINE_SYNC_EVENTS : submits

    VEHICLES ||--o{ DELIVERIES : carries
    VEHICLES ||--o{ GPS_LOGS : emits

    DELIVERIES ||--o{ ROUTES : has
    DELIVERIES ||--o{ DELIVERY_EVENTS : logs

    ROUTES ||--o{ ROUTE_INCIDENTS : intersects
    ROAD_INCIDENTS ||--o{ ROUTE_INCIDENTS : affects

    USERS {
        uuid id PK
        string name
        string email UK
        string password_hash "Argon2"
        string role "ADMIN | DRIVER | FIELD_OFFICER"
        string phone
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    VEHICLES {
        uuid id PK
        string registration_number UK
        string vehicle_type
        uuid driver_id FK
        float capacity
        string status
        timestamptz created_at
    }

    DELIVERIES {
        uuid id PK
        uuid vehicle_id FK
        string cargo_type
        text cargo_description
        string priority
        geography origin "Point 4326"
        geography destination "Point 4326"
        string status
        timestamptz scheduled_delivery
        timestamptz actual_delivery
        boolean is_synthetic
        timestamptz created_at
    }

    GPS_LOGS {
        uuid id PK
        uuid vehicle_id FK
        geography location "Point 4326"
        float latitude
        float longitude
        float speed
        float accuracy
        timestamptz device_timestamp
        timestamptz received_at
        boolean is_synthetic
    }

    ROAD_INCIDENTS {
        uuid id PK
        uuid reporter_id FK
        string incident_type "LANDSLIDE | FLOOD | ..."
        string severity "LOW | MEDIUM | HIGH | CRITICAL"
        text description
        geography location "Point 4326"
        string image_url
        string verification_status "REPORTED | UNDER_REVIEW | VERIFIED | REJECTED | RESOLVED"
        string source
        string source_reference
        boolean is_synthetic
        timestamptz reported_at
        timestamptz verified_at
        timestamptz resolved_at
    }

    ROUTES {
        uuid id PK
        uuid delivery_id FK
        geometry geometry "LineString 4326"
        float distance_km
        int estimated_duration_seconds
        string route_type "PRIMARY | ALTERNATIVE"
        string status
        timestamptz created_at
    }

    ROUTE_INCIDENTS {
        uuid route_id PK,FK
        uuid incident_id PK,FK
    }

    NOTIFICATIONS {
        uuid id PK
        uuid user_id FK
        string title
        text message
        string notification_type
        boolean is_read
        timestamptz created_at
    }

    WEATHER_OBSERVATIONS {
        uuid id PK
        geography location "Point 4326"
        float temperature
        float precipitation
        float rainfall
        float humidity
        float wind_speed
        float soil_moisture
        timestamptz observed_at
        string source
    }

    WEATHER_FORECASTS {
        uuid id PK
        geography location "Point 4326"
        timestamptz forecast_time
        float precipitation_probability
        float rainfall
        float temperature
        float wind_speed
        string source
        timestamptz fetched_at
    }

    DELIVERY_EVENTS {
        uuid id PK
        uuid delivery_id FK
        string event_type
        timestamptz event_timestamp
        text description
        uuid created_by FK
    }

    MODEL_PREDICTIONS {
        uuid id PK
        string model_name
        string model_version
        string entity_type
        uuid entity_id
        jsonb prediction
        float confidence
        string features_version
        timestamptz predicted_at
    }

    AUDIT_LOGS {
        uuid id PK
        uuid actor_id FK
        string action
        string entity_type
        uuid entity_id
        jsonb metadata
        timestamptz created_at
    }

    OFFLINE_SYNC_EVENTS {
        uuid id PK
        uuid user_id FK
        uuid client_event_id UK "Idempotency key"
        string event_type
        jsonb payload
        timestamptz received_at
        string sync_status
    }
```

---

## 2. Geospatial Data Types & Rationale

| Column Type | Used In | Why |
| --- | --- | --- |
| `geography(Point, 4326)` | `gps_logs`, `road_incidents`, `deliveries`, `weather_*` | Accurate meter-based distance & radius queries (`ST_DWithin`) across NER latitudes without manual projection math |
| `geometry(LineString, 4326)` | `routes` | Efficient storage, intersection (`ST_DWithin` / `ST_Intersects`), and GeoJSON export (`ST_AsGeoJSON`) for MapLibre |

---

## 3. Indexing Strategy

- **GiST spatial indexes:** `gps_logs.location`, `road_incidents.location`, `routes.geometry`, `weather_observations.location`, `weather_forecasts.location`.
- **Composite B-tree indexes:**
  - `gps_logs (vehicle_id, device_timestamp DESC)` — fast vehicle trail & latest position lookup.
  - `road_incidents (verification_status, severity, reported_at DESC)` — fast map & triage filters.
  - `deliveries (status, priority, scheduled_delivery)` — fast command-center queries.
  - `notifications (user_id, is_read, created_at DESC)` — fast unread inbox badge & feed.
  - `model_predictions (entity_type, entity_id, predicted_at DESC)` — fast prediction audit lookup.
  - `audit_logs (entity_type, entity_id, created_at DESC)` — fast entity history.
- **Unique constraints:**
  - `users.email`
  - `vehicles.registration_number`
  - `offline_sync_events.client_event_id` (enforces offline idempotency at the DB level)

---

## 4. Additional Tables to Consider in Phase 2

- **`refresh_tokens`** — hashed refresh token, `user_id`, `expires_at`, `revoked_at`, `replaced_by_id` (supports rotation & revocation from Module A).
- **`districts` / `states`** — optional PostGIS boundary polygons for NER district-level accessibility aggregation.

---

## 5. Data Integrity, Retention & Pagination

- **Transactions:** Verification of an incident (`road_incidents` + `route_incidents` + `notifications` + `audit_logs`) runs in a single atomic transaction.
- **GPS Retention Policy:** Configurable TTL (e.g., hot `gps_logs` kept 90 days; older tracks archived/downsampled) to prevent unbounded growth.
- **Pagination:** Every list endpoint requires bounded `limit` / `offset` (or cursor) parameters — no unbounded `SELECT *`.
- **Synthetic Data Tagging:** `is_synthetic` boolean column cleanly separates simulated telemetry/scenarios from real device/verified records.
