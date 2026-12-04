"""Tests for Member 3's population cleaning module (src/clean_population.py)."""

from src.clean_population import clean_population

CANONICAL_17_LGUS = {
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
    "Pateros",
    "Quezon City",
    "San Juan",
    "Taguig",
    "Valenzuela",
}


def test_clean_population_lgu_count_and_checksum():
    """Verify exactly 17 canonical LGUs and total 2024 NCR population of 14,001,751."""
    df = clean_population("data/raw/ncr_population_annual_pgr_raw.csv")

    assert len(df) == 17
    assert set(df["lgu"]) == CANONICAL_17_LGUS
    assert df["lgu"].nunique() == 17
    assert df["pop_2024"].isna().sum() == 0
    assert int(df["pop_2024"].sum()) == 14_001_751


def test_clean_population_positive_values_and_schema():
    """Verify all LGU populations are strictly positive integers and required columns exist."""
    df = clean_population("data/raw/ncr_population_annual_pgr_raw.csv")

    assert {"lgu", "pop_2024"}.issubset(df.columns)
    assert (df["pop_2024"] > 0).all()
    assert df.loc[df["lgu"] == "Quezon City", "pop_2024"].iloc[0] == 3_084_270
    assert df.loc[df["lgu"] == "Navotas", "pop_2024"].iloc[0] == 252_878
