from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.dedup_classify import (
    classify_facility_category,
    deduplicate_spatial_numpy,
    map_service_group,
    normalize_facility_name,
    run_dedup_classify,
)
from src.integrate_analyze import (
    EXPECTED_NCR_POP_SUM,
    LOW_COVERAGE_LGUS,
    compute_per_10k_and_quartiles,
    compute_service_mix_shares,
    fit_ols_facility_on_pop,
    run_integrate_analyze,
)


def test_normalize_facility_name_and_30m_dedup() -> None:
    norm_series = normalize_facility_name(pd.Series(["  Mercury Drug  ", None, np.nan]))
    assert list(norm_series) == ["mercury drug", "", ""]

    df = pd.DataFrame(
        [
            {
                "osm_id": 1,
                "name": "TGP Pharmacy",
                "lgu": "Makati",
                "lon": 121.02000,
                "lat": 14.55000,
                "amenity": "pharmacy",
                "healthcare": "pharmacy",
                "healthcare.speciality": np.nan,
            },
            {
                "osm_id": 2,
                "name": "tgp pharmacy",
                "lgu": "Makati",
                "lon": 121.02020,
                "lat": 14.55015,
                "amenity": "pharmacy",
                "healthcare": "pharmacy",
                "healthcare.speciality": np.nan,
            },
            {
                "osm_id": 3,
                "name": "TGP Pharmacy",
                "lgu": "Makati",
                "lon": 121.03000,
                "lat": 14.56000,
                "amenity": "pharmacy",
                "healthcare": "pharmacy",
                "healthcare.speciality": np.nan,
            },
            {
                "osm_id": 4,
                "name": np.nan,
                "lgu": "Makati",
                "lon": 121.02000,
                "lat": 14.55000,
                "amenity": "clinic",
                "healthcare": "clinic",
                "healthcare.speciality": np.nan,
            },
        ]
    )

    kept, audit = deduplicate_spatial_numpy(df, threshold_deg=0.0003)
    assert len(kept) == 3
    assert len(audit) == 1
    assert audit.iloc[0]["osm_id"] == 2
    assert bool(audit.iloc[0]["dedup_flag"]) is True


def test_seven_category_classification_and_service_group() -> None:
    df = pd.DataFrame(
        [
            {"amenity": "hospital", "healthcare": "clinic", "healthcare.speciality": np.nan},
            {"amenity": np.nan, "healthcare": "laboratory", "healthcare.speciality": np.nan},
            {"amenity": "pharmacy; restaurant", "healthcare": "pharmacy", "healthcare.speciality": np.nan},
            {"amenity": "dentist", "healthcare": np.nan, "healthcare.speciality": np.nan},
            {"amenity": np.nan, "healthcare": "specialist", "healthcare.speciality": "cardiology"},
            {"amenity": "clinic", "healthcare": "clinic", "healthcare.speciality": np.nan},
            {"amenity": "cafe", "healthcare": np.nan, "healthcare.speciality": np.nan},
        ]
    )

    cats = classify_facility_category(df)
    groups = map_service_group(cats)

    assert list(cats) == [
        "Hospital",
        "Laboratory/diagnostic",
        "Pharmacy",
        "Dental",
        "Specialty clinic",
        "General clinic",
        "Other/unclassified",
    ]
    assert list(groups) == [
        "Hospital",
        "Laboratory/diagnostic",
        "Pharmacy",
        "Clinic",
        "Clinic",
        "Clinic",
        "Other/unclassified",
    ]


def test_per_10k_quartiles_ols_and_service_shares() -> None:
    df = pd.DataFrame(
        {
            "lgu": ["A", "B", "C", "D"],
            "pop_2024": [100_000, 200_000, 300_000, 400_000],
            "pharmacy_n": [10, 20, 30, 40],
            "clinic_n": [5, 15, 25, 35],
            "general_n": [3, 10, 15, 20],
            "specialty_n": [2, 5, 10, 15],
            "dental_n": [0, 0, 0, 0],
            "hospital_n": [0, 0, 0, 0],
            "lab_n": [0, 0, 0, 0],
            "other_n": [0, 0, 0, 0],
            "total_n": [15, 35, 55, 75],
        }
    )

    res = compute_per_10k_and_quartiles(df, "pharmacy_n")
    res, summary = fit_ols_facility_on_pop(res, "pharmacy_n", x_col="pop_2024")
    res = compute_service_mix_shares(res)

    assert "pharmacy_per_10k" in res.columns
    assert "pharmacy_quartile" in res.columns
    assert {"pharmacy_pred", "pharmacy_resid", "pharmacy_std_resid"}.issubset(res.columns)
    assert summary["r_squared"] == pytest.approx(1.0)
    assert res["pharmacy_share"].iloc[0] == pytest.approx(10 / 15)


def test_end_to_end_dedup_classify_and_integrate_analyze(tmp_path: Path) -> None:
    lgus_17 = [
        "Caloocan",
        "Las Piñas",
        "Makati",
        "Malabon",
        "Mandaluyong",
        "Manila",
        "Marikina",
        "Muntinlupa",
        "Navotas",
        "Parañaque",
        "Pasay",
        "Pasig",
        "Quezon",
        "San Juan",
        "Taguig",
        "Valenzuela",
        "Pateros",
    ]
    base_pop = EXPECTED_NCR_POP_SUM // len(lgus_17)
    remainder = EXPECTED_NCR_POP_SUM - (base_pop * len(lgus_17))
    pops = [base_pop + (remainder if i == 0 else 0) for i in range(len(lgus_17))]

    pop_df = pd.DataFrame({"lgu": lgus_17, "pop_2024": pops})
    pop_path = tmp_path / "pop_clean.csv"
    pop_df.to_csv(pop_path, index=False)

    fac_step2_df = pd.DataFrame(
        [
            {
                "osm_id": 101,
                "name": "City Drug",
                "lgu": "Quezon City",
                "lon": 121.0400,
                "lat": 14.6400,
                "amenity": "pharmacy",
                "healthcare": "pharmacy",
                "healthcare.speciality": np.nan,
            },
            {
                "osm_id": 102,
                "name": "City Drug",
                "lgu": "Quezon City",
                "lon": 121.0401,
                "lat": 14.6401,
                "amenity": "pharmacy",
                "healthcare": "pharmacy",
                "healthcare.speciality": np.nan,
            },
            {
                "osm_id": 103,
                "name": "St. Jude Clinic",
                "lgu": "Manila",
                "lon": 120.9800,
                "lat": 14.5900,
                "amenity": "clinic",
                "healthcare": "clinic",
                "healthcare.speciality": np.nan,
            },
        ]
    )
    fac_step2_path = tmp_path / "fac_step2.csv"
    fac_step2_df.to_csv(fac_step2_path, index=False)

    fac_clean_path = tmp_path / "fac_clean.csv"
    audit_path = tmp_path / "dedup_audit.csv"
    master_path = tmp_path / "lgu_master.csv"

    fac_clean, audit = run_dedup_classify(
        step2_path=fac_step2_path,
        out_path=fac_clean_path,
        audit_path=audit_path,
    )
    assert len(fac_clean) == 2
    assert len(audit) == 1

    master, ctab = run_integrate_analyze(
        fac_clean_path=fac_clean_path,
        pop_clean_path=pop_path,
        out_path=master_path,
    )
    assert len(master) == 17
    assert master["pop_2024"].sum() == EXPECTED_NCR_POP_SUM
    assert master["total_n"].sum() == len(fac_clean)
    assert set(master.loc[master["low_coverage_flag"], "lgu"]) == LOW_COVERAGE_LGUS
    assert not {"name", "lon", "lat"}.intersection(master.columns)
    assert not ctab.empty