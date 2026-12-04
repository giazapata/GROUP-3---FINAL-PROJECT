# Responsibilities, Contributions, and Feedback

## Week 8 Responsibilities

| Member | Responsibility |
|---|---|
| **Gianela Zapata** | Created the shared group repository, granted access to all members and the instructor, and captured the current commit hash for the proposal. Wrote the study group details, project title, target audience, disaster preparedness problem statement, and 2–3 analytical questions (e.g., health facility density relative to population risk). Created the component mapping table (acquisition, validation, cleaning, integration, analysis, visualization, testing, execution) and assigned a primary programmer and reviewer for each stage.|
| **Patrick Raphael Lista** | Wrote the metadata section for Dataset 1 (Health Facility Locations) provider, source URL, coverage, fields, and known limitations. Extracted a representative sample slice (CSV/Excel) of the health facilities dataset and uploaded it to the repository. Coordinated with Patricia Ann Mae Pascual to confirm the common joining column (e.g., Province, Municipality, or Region_Code). Sent the Dataset 1 sample file to Maureen Joi Cruz so coding could begin..|
| **Patricia Ann Mae Pascual** | Found and downloaded a relevant 2nd dataset that paired with health facilities (e.g., PSA Population Data per Municipality/Province or NDRRMC/NOAH Disaster Hazard Risk Data). Wrote the metadata section for Dataset 2 (provider, source URL, coverage, fields, limitations, and integration key). Extracted a sample slice of Dataset 2, uploaded it to the repo, and sent it to Maureen Joi Cruz. Wrote the risk assessment covering all 6 mandatory areas (data access, key mismatches, missing information, privacy, scope, schedule) with fallback strategies. |
| **Maureen Joi Cruz** | Wrote the initial Python script/notebook using Pandas and NumPy to: Load sample files for both datasets. Displayed columns, data types (.dtypes), and array/dataframe shapes (.shape). Reported data quality issues (e.g., missing coordinates, unformatted text, missing population counts). Added code comments explicitly linking dataset variables back to Gianela Zapata's analytical questions.|
| **Audrey Paulynne Olaybar** | Compiled all written sections into 01_Week_8_Proposal.md, formatted headers cleanly, and exported the final 2–3 page PDF. Packaged the final submission ZIP containing the inspection code and both sample data files. Completed 03_Responsibilities_Contributions_Feedback.md, documenting task assignments and contributions for all 5 members.|

These responsibilities reflect the group's assigned tasks for the Week 8 Check-in 1 proposal and programming plan. Responsibilities and contributions will be updated as the project progresses.

## Week 8 Contributions

- The group selected two primary datasets: the Philippines Health Facilities dataset (OpenStreetMap export on HDX, modified May 2026) and the 2024 Census of Population (POPCEN) dataset from the Philippine Statistics Authority (PSA).
- The group defined the spatial scope focusing on the 17 Local Government Units (16 cities and 1 municipality) in the National Capital Region (NCR / Metro Manila) and established three core analytical questions targeting health facility capacity benchmarks, density relative to population, and service specialization distribution
- The group conducted an initial profiling and data quality assessment, identifying key issues such as non-standardized LGU text formatting (e.g., thousands separators and footnote artifacts in PSA data), incomplete capacity/specialty attributes for smaller clinics, and missing geographic coordinates
- The group verified the joining mechanism between both datasets by planning the standardization of the municipal/city keys (addr:city in Dataset 1 mapped to REGION, PROVINCE, AND CITY/MUNICIPALITY in Dataset 2).
- The group structured, formatted, and compiled all written components into the Week 8 check-in proposal and programming plan.

## Peer Review and Collaboration

Each member will review the work of other group members as the project progresses. Reviews, revisions, and collaboration will be recorded in this file.

| Date | Member | Work Reviewed | Reviewer | Comments / Changes |
|---|---|---|---|---|
| TBD | TBD | TBD | TBD | To be updated |
| TBD | TBD | TBD | TBD | To be updated |

## Instructor Feedback

| Date | Feedback | Action Taken | Owner | Evidence |
|---|---|---|---|---|
| TBD | Week 8 check-in feedback | To be updated after the check-in | TBD | TBD |

## Future Contributions

The responsibilities listed above are for the Week 8 Check-in 1 proposal and programming plan. As the project continues, the group will record actual coding contributions, peer reviews, revisions, instructor feedback, and other substantive work in this file.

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

