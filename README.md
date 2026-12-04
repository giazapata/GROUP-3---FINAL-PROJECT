# Spatial Equity in Healthcare: Mapping Facility Densities and Specialization Gaps Across NCR

- **Course & Section:** 2DSA1 — Group 3
- **Repository URL:** https://github.com/giazapata/GROUP-3---FINAL-PROJECT
- **Repository Visibility & Access:** Private repository with Collaborator/Read access granted to the course instructor (`giazapata/GROUP-3---FINAL-PROJECT`).
- **Final Submission Commit SHA:** `<PASTE_FINAL_COMMIT_SHA_HERE>` *(retrieve via `git rev-parse HEAD` on `main` after final merge)*

---

## 1. Problem Statement & Research Questions

Rapid urbanization across the National Capital Region (NCR) of the Philippines—comprising 16 highly urbanized cities and 1 municipality with an official 2024 population of **14,001,751**—creates substantial disparities in healthcare accessibility. Raw facility counts obscure per-capita coverage differences between commercial centers and high-density residential cities, while combining crowdsourced OpenStreetMap (OSM) health records with official Philippine Statistics Authority (PSA) census headcounts introduces unstandardized municipal labels, out-of-region boundary leaks, and duplicate map nodes.

Following initial data inspection (which revealed that `capacity.persons` is overwhelmingly missing across OSM entries), this pipeline evaluates facility-count density screening, peer-based population scaling, and service specialization across all 17 NCR LGUs through three research questions:

1. **RQ1 (Per-Capita Facility Density):** How do pharmacy and clinic densities per 10,000 population differ across the 17 NCR LGUs?
2. **RQ2 (Population Scaling & Peer Regression):** Do pharmacy and clinic counts keep pace with LGU population size, or do certain LGUs exhibit significantly fewer facilities than peer-based Ordinary Least Squares (OLS) population regression predicts?
3. **RQ3 (Co-Location & Seven-Category Service Mix):** Are pharmacy and clinic gaps concentrated in the same LGUs, and how does the broader seven-category service mix (retail vs. specialized clinical/hospital services) vary across NCR?

---

## 2. Group Members & Responsibilities

| Member | Primary Responsibility | Assigned Modules & Deliverables | Peer Reviewer |
| :--- | :--- | :--- | :--- |
| **CRUZ, Maureen Joi** | Demographic Cleaning, Quality Profiling & Reproducibility Audit | `src/clean_population.py`, `src/quality_audit.py` | LISTA, Patrick Raphael |
| **LISTA, Patrick Raphael** | Data Acquisition, Coordinate Repair & Pipeline Reliability | `src/acquisition.py`, `src/logging_config.py`, `src/step1_coords.py` | CRUZ, Maureen Joi |
| **OLAYBAR, Audrey Paulynne** | Parameterized Visualization & Performance Benchmarking | `src/visualize.py`, `src/benchmark.py` | ZAPATA, Gianela |
| **PASCUAL, Patricia Ann Mae** | Spatial Deduplication, Classification & Master Integration | `src/dedup_classify.py`, `src/integrate_analyze.py` | OLAYBAR, Audrey Paulynne |
| **ZAPATA, Gianela** | Modular Architecture & NumPy Spatial Computations | `src/spatial_utils.py`, `src/step2_lgu.py`, `tests/test_dedup_classify.py`, `README.md` | PASCUAL, Patricia Ann Mae |

---

## 3. Repository Folder Structure

```text
GROUP-3---FINAL-PROJECT/
├── data/
│   ├── raw/
│   │   ├── ncr_health_facilities_raw.csv        # Immutable HOT/OSM snapshot (731 rows, 16 cols)
│   │   └── ncr_population_annual_pgr_raw.csv    # Immutable PSA 2024 POPCEN snapshot
│   ├── interim/
│   │   ├── fac_step1.csv                        # Parsed float64 coordinates & cleaned schema (731 rows)
│   │   └── fac_step2.csv                        # NCR-scoped & LGU-standardized facilities (728 rows)
│   └── processed/
│       ├── pop_clean.csv                        # Cleaned July 1, 2024 LGU populations (17 rows)
│       ├── fac_clean.csv                        # Deduplicated & 7-category classified facilities (725 rows)
│       └── lgu_master.csv                       # Final integrated 17-LGU analytical table (17 rows)
├── docs/
│   ├── facilities_data_dictionary.md            # Schema & field definitions for OSM facilities
│   ├── population_data_documentation.md         # Schema & cleaning rules for PSA 2024 POPCEN
│   └── report_acquisition_testing.md            # Acquisition contracts & defect verification notes
├── figures/                                     # High-resolution PNG charts (Figures 1–3)
├── logs/                                        # Structured pipeline execution logs
├── Notebooks/
│   └── ncr_health_facilities_analysis.ipynb     # End-to-end execution & analytical narrative notebook
├── outputs/
│   └── benchmark_report.md                      # Vectorized NumPy vs. pure-Python runtime benchmark
├── src/
│   ├── __init__.py
│   ├── acquisition.py                           # Raw file existence & schema contract validation
│   ├── logging_config.py                        # Uniform console & file logging setup
│   ├── step1_coords.py                          # c(lon, lat) geometry parsing & coordinate repair
│   ├── spatial_utils.py                         # Vectorized NCR bounds, nearest-LGU & EMBO border flags
│   ├── step2_lgu.py                             # LGU normalization, Batangas purge & blank imputation
│   ├── clean_population.py                      # PSA 2024 census cleaning & regional sum assertion
│   ├── quality_audit.py                         # Stage-by-stage row, dtype & null audit profiling
│   ├── dedup_classify.py                        # 30 m spatial deduplication & 7-category typing
│   ├── integrate_analyze.py                     # 1:1 LGU join, per-10k rates, OLS residuals & flags
│   ├── visualize.py                             # Parameterized Matplotlib figures (RQ1–RQ3)
│   └── benchmark.py                             # time.perf_counter() vectorization benchmarks
├── tests/
│   ├── test_pipeline.py                         # End-to-end pipeline handoff & schema assertions
│   ├── test_step1_coords.py                     # Geometry parsing & malformed coordinate tests
│   ├── test_step2_lgu.py                        # Canonical LGU mapping, imputation & Batangas purge tests
│   ├── test_clean_population.py                 # Census parsing, footnote stripping & sum tests
│   ├── test_dedup_classify.py                   # 30 m duplicate collapse & 7-category priority tests
│   ├── test_integration.py                      # 1:1 join, Navotas 0-facility & OLS residual tests
│   └── test_visualize.py                        # Figure generation & output artifact tests
├── requirements.txt                             # Pinned Python dependencies
└── README.md
```

---

## 4. Python & Dependency Versions

- **Python Version:** Python `3.10` or higher (tested on Python `3.11+`)
- **Pinned Dependencies (`requirements.txt`):**
  - `numpy` (vectorized 3D coordinate broadcasting, planar meter distance matrices, `np.allclose` checks)
  - `pandas` (tabular cleaning, schema assertions, `validate="1:1"` relational joins)
  - `matplotlib` (parameterized publication figures for RQ1–RQ3)
  - `scipy` (OLS statistical verification)
  - `pytest` (automated unit and integration test suite)
  - `jupyter` / `ipykernel` (notebook execution)

*(See `requirements.txt` in the repository root for exact pinned package versions.)*

---

## 5. Data Access & Provenance

Both datasets are stored as immutable raw snapshots in `data/raw/` so the pipeline runs offline out-of-the-box without requiring API keys or credentials:

1. **Dataset 1 — Philippines Health Facilities (OpenStreetMap Export):**
   - **Local Path:** `data/raw/ncr_health_facilities_raw.csv` (`731` rows, `16` fields)
   - **Provider:** Humanitarian OpenStreetMap Team (HOT) / OpenStreetMap Contributors
   - **Source URL:** https://data.humdata.org/dataset/hotosm_phl_health_facilities
   - **License:** Open Database License (`ODC-ODbL`)
   - **Integration Key:** Standardized `addr.city` $\rightarrow$ `lgu`
2. **Dataset 2 — 2024 Census of Population (POPCEN) Official Counts:**
   - **Local Path:** `data/raw/ncr_population_annual_pgr_raw.csv` (`17` NCR LGUs; `14,001,751` residents as of July 1, 2024)
   - **Provider:** Philippine Statistics Authority (PSA)
   - **Source URL:** https://psa.gov.ph/content/2024-census-population-popcen-population-counts-declared-official-president
   - **License:** Creative Commons Attribution License (`CC-BY`)
   - **Integration Key:** Cleaned `REGION, PROVINCE, AND CITY/MUNICIPALITY` $\rightarrow$ `lgu`

---

## 6. Exact Setup, Execution & Testing Steps

### Step 1: Clone the Repository
```powershell
git clone [https://github.com/giazapata/GROUP-3---FINAL-PROJECT.git](https://github.com/giazapata/GROUP-3---FINAL-PROJECT.git)
cd GROUP-3---FINAL-PROJECT
```

### Step 2: Create a Virtual Environment & Install Dependencies

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

**macOS / Linux (Bash/Zsh):**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Run the Full Data Engineering & Analytics Pipeline
Execute the modular pipeline stages sequentially from the repository root:

```powershell
python -m src.step1_coords
python -m src.step2_lgu
python -m src.clean_population
python -m src.dedup_classify
python -m src.integrate_analyze
python -m src.visualize
python -m src.benchmark
```

*(Alternatively, open `Notebooks/ncr_health_facilities_analysis.ipynb` in VSCode or Jupyter and run **Restart & Run All** to execute all stages, tables, and charts in one pass.)*

### Step 4: Run the Automated Test Suite (`pytest`)
Run all **67 unit and integration tests** across the 7 test modules in `tests/`:

```powershell
python -m pytest -v
```

Expected result: `67 passed` (`100%` passing).

---

## 7. Output Locations

Running the pipeline generates and updates the following deterministic artifacts:

| Artifact Path | Stage / Generator | Description & Verification Checksum |
| :--- | :--- | :--- |
| `data/interim/fac_step1.csv` | `src/step1_coords.py` | `731` rows, `9` columns; `0` null coordinates, `0` duplicate `osm_id` |
| `data/interim/fac_step2.csv` | `src/step2_lgu.py` | `728` rows (purges 3 San Juan, Batangas records); `0` null `lgu`, includes `lgu_method` & `embo_border_flag` |
| `data/processed/pop_clean.csv` | `src/clean_population.py` | `17` rows; `pop_2024.sum() == 14,001,751` |
| `data/processed/fac_clean.csv` | `src/dedup_classify.py` | `725` rows (collapses 3 $\le 30\text{ m}$ duplicate pairs); mutually exclusive 7-category labels (`other_n == 0`) |
| `data/processed/lgu_master.csv` | `src/integrate_analyze.py` | `17` rows (preserves Navotas with `0` mapped facilities); per-10k densities, OLS $z$-scores & `low_coverage_flag` |
| `figures/*.png` | `src/visualize.py` | **Figure 1** (Per-capita quartile lollipop rankings), **Figure 2** (OLS count-vs-population scatter), **Figure 3** (Co-location quadrant & 7-category stacked bar chart) |
| `outputs/benchmark_report.md` | `src/benchmark.py` | Runtime & `np.allclose` verification comparing vectorized NumPy (`~10 ms`) vs. pure-Python nested loops (`~240 ms`) |
| `logs/pipeline.log` | `src/logging_config.py` | Timestamped execution audit trail across pipeline stages |

---

## 8. Limitations & Responsible Use

- **Crowdsourced Mapping Completeness:** OpenStreetMap reflects volunteer mapping coverage alongside physical infrastructure. Zero or near-zero mapped counts in northern CAMANAVA cities (**Navotas**: `0`, **Malabon**: `2`, **Caloocan**: `14`) are flagged with `low_coverage_flag = True` and must be cross-validated against official DOH National Health Facility Registry (NHFR) and FDA licensed pharmacy directories prior to policy or capital allocation decisions.
- **Administrative Boundary Permeability:** Municipal aggregations treat LGU borders as closed even though residents living near city boundaries routinely access pharmacies and clinics in neighboring jurisdictions.
- **Unweighted Facility Capacity:** Because `capacity.persons` is missing across the majority of OSM entries, each mapped node carries equal weight regardless of hospital bed count, clinical staffing, or operating hours.
- **Computational Scaling Trade-Off:** Vectorized NumPy pairwise distance matrices scale as $O(N^2)$ in memory (`~4.2 MB` for $N = 728$ facilities), which is negligible at the NCR regional scale but would require a spatial index (`scipy.spatial.cKDTree`) for nationwide datasets ($N > 50,000$).
- **Data Privacy:** Both source datasets contain strictly public macro-level statistics and open map nodes with zero Personally Identifiable Information (PII).
