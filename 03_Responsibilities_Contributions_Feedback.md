## Final Project Contributions (Implementation & Delivery)

### Individual Coding & Documentation Contributions

| Member | Assigned Role & Branch | Primary Modules & Deliverables | Key Contributions & Verification |
| :--- | :--- | :--- | :--- |
| **Patrick Raphael Lista** (Member 1) | Data Acquisition, Coordinate Repair & Reliability Testing (`member1-coords`) | `src/acquisition.py`, `src/step1_coords.py`, `src/logging_config.py`, `tests/test_pipeline.py`, `tests/test_step2_lgu.py`, `docs/facilities_data_dictionary.md`, `docs/report_acquisition_testing.md`, `data/interim/fac_step1.csv` | Archived read-only raw datasets; fixed unquoted R `c(lon, lat)` header-shift defect via explicit header parsing and `index_col=False`; parsed `lon`/`lat` as `float64`, backfilled blank `name` entries from `name.en`, and enforced the `(731, 9)` handoff schema; built shared logger and `pytest` suite (`9 passed`). |
| **Gianela Zapata** (Member 2) | LGU Standardization & Spatial Imputation (`member2-lgu`) | `src/step2_lgu.py`, `tests/test_step2_lgu.py` | Standardized `addr.city` across all 17 NCR LGUs, removed non-NCR outliers (728 valid rows), and imputed missing LGU assignments via address parsing and spatial proximity with full `lgu_method` provenance tracking. |
| **Maureen Joi Cruz** (Member 3) | Population Cleaning & Data Quality Audit (`member3-population`) | `src/clean_population.py`, `src/quality_audit.py` | Cleaned and standardized PSA 2024 POPCEN population counts across the 17 NCR LGUs, resolved formatting/footnote artifacts, and implemented automated data quality audits. |
| **Patricia Ann Mae Pascual** (Member 4) | Spatial Metrics, Aggregation & Analysis (`member4-analysis`) | `src/analysis.py`, `figures/` | Merged cleaned facilities with 2024 LGU population data, computed facility density per capita and specialization gaps across NCR LGUs, and generated analytical summary tables and visualizations. |
| **Audrey Paulynne Olaybar** (Member 5) | Pipeline Integration, Reporting & Packaging (`member5-integration`) | `main.py`, `README.md`, `03_Responsibilities_Contributions_Feedback.md`, final report | Integrated all sequential pipeline stages end-to-end, verified reproducible execution from raw CSVs to final outputs, compiled the final group report, and packaged final deliverables. |

---

### Peer Review and Collaboration Log

| Date | Member | Work Reviewed | Reviewer | Comments / Changes |
| :--- | :--- | :--- | :--- | :--- |
| Dec 4, 2026 | Patrick Raphael Lista | PR `member1-coords` (`acquisition.py`, `step1_coords.py`, `test_pipeline.py`, `logging_config.py`, `facilities_data_dictionary.md`) | Maureen Joi Cruz | Verified `(731, 9)` schema handoff, `float64` coordinate parsing, and 9/9 passing `pytest` suite. Approved and merged into `main`. |
| Dec 4, 2026 | Maureen Joi Cruz | PR `member3-population` (`clean_population.py`, `quality_audit.py`) | Patrick Raphael Lista | Verified 17-LGU population parity, clean numeric casting, and passing quality audit checks. Approved and merged into `main`. |
| Dec 4, 2026 | Gianela Zapata | PR `member2-lgu` (`step2_lgu.py`) | Audrey Paulynne Olaybar | Confirmed 728-row NCR facility output, 17-LGU standardization, and `test_step2_lgu.py` parity. Approved and merged into `main`. |
| Dec 4, 2026 | Patricia Ann Mae Pascual | PR `member4-analysis` (`analysis.py`, visualizations) | Gianela Zapata | Verified per-capita density metrics, specialization breakdown, and figure outputs. Approved and merged into `main`. |
| Dec 4, 2026 | Audrey Paulynne Olaybar | PR `member5-integration` (`main.py`, final report & packaging) | Patricia Ann Mae Pascual | Confirmed end-to-end pipeline execution, complete documentation, and repository cleanliness. Approved and merged into `main`. |

---

