"""Tests for end-to-end LGU integration and equity metrics (src/integrate_analyze.py)."""

import numpy as np
import pandas as pd
import pytest

from src.integrate_analyze import run_integrate_analyze


def test_integrate_analyze_preserves_all_17_lgus_and_navotas_zero():
    """Verify 1:1 left join retains all 17 LGUs including Navotas with 0 facilities."""
    master, xtab = run_integrate_analyze(
        fac_clean_path="data/processed/fac_clean.csv",
        pop_clean_path="data/interim/pop_clean.csv",
        out_path="data/processed/lgu_master.csv",
    )

    assert len(master) == 17
    assert int(master["pop_2024"].sum()) == 14_001_751
    assert int(master["total_n"].sum()) == 725

    navotas = master.loc[master["lgu"] == "Navotas"].iloc[0]
    assert int(navotas["total_n"]) == 0
    assert int(navotas["pharmacy_n"]) == 0
    assert int(navotas["clinic_n"]) == 0
    assert navotas["pharmacy_per_10k"] == 0.0
    assert navotas["clinic_per_10k"] == 0.0
    assert bool(navotas["low_coverage_flag"]) is True
    assert not xtab.empty


def test_service_shares_and_ols_residuals():
    """Verify service shares sum to 1.0 for active LGUs and OLS residuals sum to ~0."""
    master = pd.read_csv("data/processed/lgu_master.csv")

    share_cols = [
        "general_share",
        "specialty_share",
        "dental_share",
        "hospital_share",
        "lab_share",
        "other_share",
        "pharmacy_share",
    ]
    active = master.loc[master["total_n"] > 0]
    row_sums = active[share_cols].sum(axis=1)
    assert np.allclose(row_sums, 1.0, atol=1e-6)

    zero_lgus = master.loc[master["total_n"] == 0]
    assert (zero_lgus[share_cols].isna().sum().sum()) == 0
    assert (zero_lgus[share_cols].sum(axis=1) == 0.0).all()

    assert np.isclose(master["pharmacy_resid"].mean(), 0.0, atol=1e-6)
    assert np.isclose(master["clinic_resid"].mean(), 0.0, atol=1e-6)


def test_missing_input_raises_file_not_found(tmp_path):
    """Verify clear FileNotFoundError when upstream CSVs are missing."""
    with pytest.raises(FileNotFoundError):
        run_integrate_analyze(
            fac_clean_path=tmp_path / "nonexistent_fac.csv",
            pop_clean_path="data/interim/pop_clean.csv",
            out_path=tmp_path / "out.csv",
        )

def test_lgu_master_keeps_quezon_city():
    master = pd.read_csv("data/processed/lgu_master.csv")
    lgus = set(master["lgu"])
    assert "Quezon City" in lgus
    assert "Quezon" not in lgus
    row = master.loc[master["lgu"] == "Quezon City"].iloc[0]
    assert row["total_n"] == 159
    assert row["pop_2024"] == 3084270