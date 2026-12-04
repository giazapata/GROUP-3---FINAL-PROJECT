# Population Data Documentation — NCR 2024 Census of Population (POPCEN)

## 1. Source URL & Access Date
- **Source URL:** `https://psa.gov.ph/content/2024-census-population-popcen-population-counts-declared-official-president`
- **Access Date:** October 2026

## 2. Provenance & Input Version/Date
- **Provider:** Philippine Statistics Authority (PSA), 2024 Census of Population (POPCEN)
- **Dataset Title:** *2024 Census of Population (POPCEN) Population Counts Declared Official by the President* — Table B (*Population and Annual Population Growth Rate by Province, City, and Municipality — National Capital Region: 2010, 2015, 2020, and 2024 Population Censuses*)
- **Input Version / Date:** Official 2024 POPCEN release (reference date: July 1, 2024; declared official via Presidential Proclamation No. 973, July 2025)
- **Coverage & Unit:** 17 Local Government Units (LGUs) in the National Capital Region (16 highly urbanized cities and 1 municipality, Pateros); unit is total resident population headcount
- **Boundary Provenance Note:** City counts for Makati and Taguig reflect the Supreme Court decision in G.R. No. 235316 (dated December 1, 2021), which transferred 10 barangays from Makati to Taguig

## 3. Usage Conditions & Licensing
- **License:** Open Data with **Creative Commons Attribution License (CC-BY)**
- **Usage Conditions:** Permitted for academic storage, cleaning, transformation, and redistribution provided the Philippine Statistics Authority (PSA) is credited as the data source. Contains only aggregate LGU-level headcounts with zero personally identifiable information (PII).

## 4. Permitted Raw-Data Snapshot & Acquisition Instructions
- **Permitted Raw Snapshot:** `data/raw/ncr_population_annual_pgr_raw.csv` (38 rows × 10 columns, UTF-8 CSV) is stored unmodified in the repository as permitted under the PSA CC-BY open data license and loaded via `src.acquisition.load_raw_population()`.
- **Manual Acquisition Instructions:**
  1. Navigate to `https://psa.gov.ph/content/2024-census-population-popcen-population-counts-declared-official-president` and open the statistical tables for the **National Capital Region (NCR)**.
  2. Download *Table B: Population and Annual Population Growth Rate by Province, City, and Municipality (2010, 2015, 2020, and 2024 Population Censuses)*.
  3. Export the NCR sheet as a UTF-8 CSV without altering the title rows, blank separators, or footnotes, and save it to `data/raw/ncr_population_annual_pgr_raw.csv`.

## 5. Data Dictionary

### A. Raw Input (`data/raw/ncr_population_annual_pgr_raw.csv`)
| Raw Column / Index | Raw Header Label | Description |
| :--- | :--- | :--- |
| Column `0` | `REGION, PROVINCE, AND CITY/MUNICIPALITY` | Uppercase LGU label with `"CITY OF"` prefix or `"CITY"` suffix and trailing footnote digits (`1`, `2`) |
| Column `5` | `TOTAL POPULATION` (`01-Jul-24`) | Comma-formatted string count of total population as of July 1, 2024 |

### B. Cleaned Output (`data/interim/pop_clean.csv`)
| Column | Data Type | Nullable | Constraints / Format | Description | Example |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `lgu` | `string` (`object`) | No | Exactly 17 unique NCR LGUs; Title Case; UTF-8 preserving `ñ` | Standardized NCR city or municipality name (derived from `REGION, PROVINCE, AND CITY/MUNICIPALITY`) | `Caloocan`, `Las Piñas`, `Pateros` |
| `pop_2024` | `int64` | No | Positive integer (`> 0`); column sum `== 14001751` | Official total population headcount as of July 1, 2024 | `1712945`, `615549`, `67319` |

## 6. Quality & Integration Checks
- **Cleaning & Handoff Assertions (`src/clean_population.py`):**
  1. Trims 6 title/header rows above `NATIONAL CAPITAL REGION (NCR)` and 13 blank/footnote rows below `PATEROS`.
  2. Verifies the 17 LGU rows sum to **14,001,751** (matching the NCR total row) before dropping the aggregate row.
  3. Strips footnote digits (`1`, `2`), `"CITY OF"` prefixes, and `"CITY"` suffixes; applies Title Case while preserving `ñ` (`Las Piñas`, `Parañaque`); strips commas and casts `pop_2024` to `int64`.
  4. Asserts `len(df) == 17`, zero missing values, `pop_2024` dtype `int64`, and column sum `== 14,001,751` prior to saving `data/interim/pop_clean.csv`.
- **Stage Profiling (`src/quality_audit.py`):**
  - `profile(df, stage)` logs row counts, column dtypes, and missing value counts/percentages across pipeline stages (`raw` → `step1` → `step2` → `clean` → `master`) and exports before/after comparison tables.
- **Integration Readiness (`lgu` Key):**
  - Produces the 17 standardized LGU keys (`Caloocan`, `Las Piñas`, `Makati`, `Malabon`, `Mandaluyong`, `Manila`, `Marikina`, `Muntinlupa`, `Navotas`, `Parañaque`, `Pasay`, `Pasig`, `Quezon`, `San Juan`, `Taguig`, `Valenzuela`, `Pateros`) used for 1-to-1 LGU alignment in the downstream master merge (`tests/test_clean_population.py` and `tests/test_integration.py`)[cite: 1, 5, 8, 9, 10].