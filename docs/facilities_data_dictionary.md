# Facilities Dataset Documentation & Data Dictionary

## Source & Licensing
- **Dataset:** Philippines Health Facilities (OpenStreetMap Export) — `ncr_health_facilities_raw.csv`
- **Source Platform:** Humanitarian Data Exchange (HDX)
- **License:** Open Database License (ODbL) — © OpenStreetMap contributors
- **Access Date:** October 2026 (archived read-only in `data/raw/ncr_health_facilities_raw.csv`)
- **Raw Dimensions:** 731 rows × 15 header columns (16 comma-delimited tokens due to unquoted R `c(lon, lat)` geometry pair)

## Step 1 Cleaned Schema (`data/interim/fac_step1.csv` — 731 rows × 9 columns)

| Column | Data Type | Description |
| :--- | :--- | :--- |
| `osm_id` | `int64` | Unique OpenStreetMap feature identifier (zero duplicates). |
| `name` | `string` | Facility name, whitespace-trimmed and backfilled from `name.en` where blank. |
| `amenity` | `string` | Primary OSM amenity tag (e.g., `pharmacy`, `clinic`, `hospital`, `doctors`, `dentist`). |
| `healthcare` | `string` | OSM healthcare classification tag (e.g., `pharmacy`, `clinic`, `laboratory`, `centre`). |
| `healthcare.speciality` | `string` | Specific medical specialty tag when available (e.g., `dentistry`, `radiology`, `dialysis`). |
| `addr.city` | `string` | Raw city/municipality label from OSM address tags (standardized to 17 NCR LGUs in Step 2). |
| `addr.full` | `string` | Full street/barangay/city address string used to impute missing `addr.city` entries in Step 2. |
| `lon` | `float64` | Longitude in decimal degrees (WGS84), parsed from raw `geometry` (`c(lon`). |
| `lat` | `float64` | Latitude in decimal degrees (WGS84), parsed from split coordinate field (`lat)`). |
