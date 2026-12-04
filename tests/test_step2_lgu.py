import pandas as pd
import pytest

from src.step2_lgu import run_step2, standardize_lgu

CANONICAL_17_LGUS = {
    "Caloocan", "Las Piñas", "Makati", "Malabon", "Mandaluyong",
    "Manila", "Marikina", "Muntinlupa", "Navotas", "Parañaque",
    "Pasay", "Pasig", "Quezon City", "San Juan", "Taguig",
    "Valenzuela", "Pateros",
}


def test_step2_row_count_and_lgu_parity():
    """Verify Batangas outliers removed (728 rows) and all lgu values match the 17 NCR LGUs."""
    df_step1 = pd.read_csv("data/interim/fac_step1.csv")
    out = standardize_lgu(df_step1)

    assert len(out) == 728
    assert set(out["lgu"].unique()).issubset(CANONICAL_17_LGUS)
    assert "addr.city" not in out.columns
    assert "addr.full" not in out.columns
    assert "embo_border_flag" in out.columns


def test_step2_imputation_method_provenance():
    """Verify lgu_method tracks original, variant_map, addr_full, or nearest_neighbor with zero nulls."""
    df_step1 = pd.read_csv("data/interim/fac_step1.csv")
    out = standardize_lgu(df_step1)

    assert out["lgu"].isna().sum() == 0
    assert out["lgu_method"].isna().sum() == 0

    valid_methods = {"original", "variant_map", "addr_full", "nearest_neighbor"}
    assert set(out["lgu_method"].unique()).issubset(valid_methods)
    assert out["lgu_method"].value_counts()["original"] == 679
    assert out["lgu_method"].value_counts()["addr_full"] == 26
    assert out["lgu_method"].value_counts()["variant_map"] == 23


def test_step2_nearest_neighbor_fallback():
    """Verify completely blank addr.city and addr.full falls back to nearest_neighbor LGU."""
    df_step1 = pd.read_csv("data/interim/fac_step1.csv")
    df_step1.loc[0, "addr.city"] = None
    df_step1.loc[0, "addr.full"] = None

    out = standardize_lgu(df_step1)

    assert len(out) == 728
    assert out["lgu"].isna().sum() == 0
    assert (out["lgu_method"] == "nearest_neighbor").sum() == 1
    assert set(out["lgu"].unique()).issubset(CANONICAL_17_LGUS)


def test_run_step2_writes_csv(tmp_path):
    """Verify run_step2 writes the standardized output CSV to disk."""
    out_file = tmp_path / "fac_step2.csv"
    out = run_step2(
        input_path="data/interim/fac_step1.csv",
        output_path=str(out_file),
    )

    assert out_file.exists()
    reloaded = pd.read_csv(out_file)
    assert len(reloaded) == 728
    assert list(reloaded.columns) == list(out.columns)