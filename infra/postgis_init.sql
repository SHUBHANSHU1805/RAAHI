-- PostgreSQL + PostGIS spatial extensions and geography columns for RAAHI.
-- Run this when deploying against PostgreSQL + PostGIS (Docker / Cloud).

CREATE EXTENSION IF NOT EXISTS postgis;

-- Example PostGIS columns and GIST spatial indexes applied after SQLAlchemy table creation:
ALTER TABLE gps_logs
  ADD COLUMN IF NOT EXISTS geom geography(Point, 4326)
  GENERATED ALWAYS AS (ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography) STORED;

ALTER TABLE road_incidents
  ADD COLUMN IF NOT EXISTS geom geography(Point, 4326)
  GENERATED ALWAYS AS (ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography) STORED;

CREATE INDEX IF NOT EXISTS idx_gps_logs_geom ON gps_logs USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_road_incidents_geom ON road_incidents USING GIST (geom);

-- Sample spatial query: find open/verified incidents within 2 km of a vehicle position:
-- SELECT id, title, severity, ST_Distance(geom, ST_MakePoint(:lng, :lat)::geography) / 1000.0 AS distance_km
-- FROM road_incidents
-- WHERE status IN ('open', 'verified')
--   AND ST_DWithin(geom, ST_MakePoint(:lng, :lat)::geography, 2000)
-- ORDER BY distance_km ASC;
