# RAAHI — Dataset Strategy (North Eastern Region / SIH26002)

> **Core rule:** Never fabricate real-world incidents or label synthetic data as real. Every processed dataset gets a manifest entry and data dictionary inside `ml/`.

---

## 1. Public Data Sources

| # | Dataset | Provider & URL | Access Method | License / Constraints | Purpose in RAAHI |
| --- | --- | --- | --- | --- | --- |
| 1 | **OpenStreetMap (NER Extract)** | Geofabrik India (`download.geofabrik.de/asia/india/`) | Manual download or scripted `.osm.pbf` fetch (only North-Eastern states) | **ODbL** (attribution required; share-alike for derived DBs) | Road network, bridges, highways, road class, routing graph |
| 2 | **NRSC Landslide Atlas** | ISRO NRSC (`nrsc.gov.in` / Bhuvan) | Inspect downloadable formats & metadata first — **do not scrape restricted layers** | Check portal terms & citation rules | Historical landslide hotspots & route proximity features |
| 3 | **Weather & Historical Archive** | Open-Meteo (`open-meteo.com/en/docs`) | REST API (historical + forecast) with spatial/temporal Redis caching | Free for non-commercial dev (check rate limits & attribution) | Rainfall, precipitation, humidity, wind, soil moisture |
| 4 | **NRSC Flood Information** | Bhuvan (`bhuvan-app1.nrsc.gov.in`) | Verify WMS/download availability & metadata first | Historical inundation ≠ live flood boundary | Flood exposure overlays & historical risk context |
| 5 | **Copernicus DEM (GLO-90 / GLO-30)** | Copernicus Data Space | GLO-90 open access; check registration for GLO-30 | Open with attribution | Elevation, slope, route elevation profile |
| 6 | **NASA GPM IMERG** *(optional)* | NASA (`gpm.nasa.gov/data/imerg`) | Earthdata account + NetCDF/HDF5 download | NASA open data policy | Cross-check satellite rainfall vs. Open-Meteo |

---

## 2. Geographic Coverage (Phase 0 Target)

Focus initially on a manageable **NER pilot corridor** (e.g., **Guwahati (Assam) – Shillong (Meghalaya) – Silchar / Kohima / Itanagar**) before scaling to all 8 NER states (Assam, Arunachal Pradesh, Manipur, Meghalaya, Mizoram, Nagaland, Sikkim, Tripura).

---

## 3. Missing Data & Synthetic Telemetry Strategy

There is no guaranteed public Indian freight-truck GPS dataset with delivery ETAs and verified road closures. Therefore:

1. **Reproducible synthetic telemetry generator (`ml/src/ingestion/`):**
   - Samples trajectories **along real OSM road-network geometries** (not random lat/lng).
   - Uses a fixed random seed & YAML config.
   - Simulates realistic mountain speeds, stops, weather slowdowns, and delays.
   - Explicitly sets `is_synthetic = true` on every row.
2. **Incident dataset separation:**
   - Every incident stores `source`, `source_reference`, `reported_at`, `collection_timestamp`, `verification_status`, and `is_synthetic`.
   - Synthetic scenarios exist solely for end-to-end testing & demos.

---

## 4. Scientific Honesty Guardrails for ML

- **ETA Regression:** Metrics computed on synthetic data prove the **pipeline works** — they must be labeled *"synthetic benchmark"* and never claimed as real-world NER ETA accuracy.
- **Road Disruption Risk:** Historical landslide inventories are *presence-only* (no landslide recorded ≠ guaranteed true negative). Avoid inventing arbitrary labels; if reliable negatives are unavailable, ship a **transparent, documented heuristic risk index** displaying its inputs, source, and timestamp.
- **Image Classification (optional):** Use documented, licensed imagery only; human verification remains mandatory.

---

## 5. Processing Pipeline (`ml/`)

```text
ml/
├── data/
│   ├── raw/         # Unmodified downloads (gitignored)
│   ├── interim/     # Validated/cleaned CRS-aligned files (gitignored)
│   ├── processed/   # Parquet / GeoParquet ML-ready datasets (gitignored)
│   └── external/    # Small reference lookup tables
├── notebooks/       # Exploration & evaluation reports
├── src/
│   ├── ingestion/
│   ├── validation/
│   ├── preprocessing/
│   ├── feature_engineering/
│   ├── training/
│   ├── evaluation/
│   ├── inference/
│   └── monitoring/
├── models/          # Versioned artifacts (gitignored)
└── tests/
```

Each processed dataset will ship with a **manifest** documenting: name, provider, URL, license, coverage, date range, format, size, variables, limitations, and preprocessing steps.
