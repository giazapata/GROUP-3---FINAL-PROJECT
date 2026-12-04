"""Reviewer tests for src/step1_coords.py (Member 1's module).

Complements tests/test_pipeline.py: those cover the basic happy path and a few
malformed strings; these add schema, dropped-column, column-order, name-cleaning,
handoff-assert, input-mutation and real-data checks.

clean_step1 ends with `assert out.shape == (731, 9)`, so every clean_step1 test
uses a full 731-row frame built by make_frame().

Run:  python -m pytest tests/test_step1_coords.py -v
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.step1_coords import clean_step1, parse_split_coordinates

EXPECTED_COLUMNS = [
    "osm_id", "name", "amenity", "healthcare", "healthcare.speciality",
    "addr.city", "addr.full", "lon", "lat",
]
DROPPED_COLUMNS = [
    "geometry", "Unnamed: 15", "building", "name.fil", "capacity.persons",
    "osm_type", "operator.type", "source", "name.en",
]
STEP1_CSV = Path("data/interim/fac_step1.csv")


def make_row(i: int) -> dict:
    """One valid raw facility row; osm_id and coordinates are unique per i."""
    return {
        "osm_id": 1000 + i,
        "osm_type": "nodes",
        "name": f"  Facility {i}  ",
        "name.en": f"Facility {i} EN",
        "name.fil": "",
        "amenity": "pharmacy",
        "building": "yes",
        "healthcare": "pharmacy",
        "healthcare.speciality": "",
        "operator.type": "private",
        "capacity.persons": "",
        "addr.full": "Ayala Ave, Makati",
        "addr.city": "  Makati  ",
        "source": "OSM",
        "geometry": f"c({121.0 + i * 0.00001:.5f}",
        "Unnamed: 15": f"{14.5 + i * 0.00001:.5f})",
    }


def make_frame(n: int = 731) -> pd.DataFrame:
    return pd.DataFrame([make_row(i) for i in range(n)])


# ------------------------- parse_split_coordinates -------------------------
def test_parse_multiple_rows_keeps_order_and_values():
    df = make_frame(5)
    out = parse_split_coordinates(df)
    assert len(out) == 5
    np.testing.assert_allclose(out["lon"], [121.0 + i * 0.00001 for i in range(5)])
    np.testing.assert_allclose(out["lat"], [14.5 + i * 0.00001 for i in range(5)])


def test_parse_keeps_other_columns():
    out = parse_split_coordinates(make_frame(3))
    assert {"osm_id", "name", "amenity", "addr.city"} <= set(out.columns)


def test_parse_does_not_modify_input():
    df = make_frame(3)
    before = df.copy(deep=True)
    parse_split_coordinates(df)
    pd.testing.assert_frame_equal(df, before)


@pytest.mark.parametrize("missing", ["geometry", "Unnamed: 15"])
def test_parse_missing_coordinate_column_raises(missing):
    df = make_frame(3).drop(columns=missing)
    with pytest.raises(ValueError, match="Missing"):
        parse_split_coordinates(df)


# ------------------------------- clean_step1 -------------------------------
def test_clean_step1_output_schema_and_order():
    out = clean_step1(make_frame())
    assert list(out.columns) == EXPECTED_COLUMNS
    assert out.shape == (731, 9)


def test_clean_step1_drops_unused_columns():
    out = clean_step1(make_frame())
    assert not set(DROPPED_COLUMNS) & set(out.columns)


def test_clean_step1_coordinates_are_float64_and_not_null():
    out = clean_step1(make_frame())
    assert out["lon"].dtype == "float64" and out["lat"].dtype == "float64"
    assert out[["lon", "lat"]].notna().all().all()


def test_clean_step1_strips_whitespace_in_name_and_city():
    out = clean_step1(make_frame())
    row = out[out["osm_id"] == 1000].iloc[0]
    assert row["name"] == "Facility 0"
    assert row["addr.city"] == "Makati"


@pytest.mark.parametrize("blank", ["", "   ", None])
def test_clean_step1_backfills_blank_name_from_name_en(blank):
    df = make_frame()
    df.loc[1, "name"] = blank
    df.loc[1, "name.en"] = "Backfilled Name"
    out = clean_step1(df)
    assert out[out["osm_id"] == 1001].iloc[0]["name"] == "Backfilled Name"


def test_clean_step1_does_not_overwrite_existing_name():
    df = make_frame()
    df.loc[2, "name"] = "Original Name"
    df.loc[2, "name.en"] = "Different English Name"
    out = clean_step1(df)
    assert out[out["osm_id"] == 1002].iloc[0]["name"] == "Original Name"


def test_clean_step1_does_not_modify_input():
    df = make_frame()
    before = df.copy(deep=True)
    clean_step1(df)
    pd.testing.assert_frame_equal(df, before)


def test_clean_step1_empty_input_raises():
    with pytest.raises(ValueError, match="empty"):
        clean_step1(make_frame().iloc[0:0])


def test_clean_step1_malformed_coordinate_raises():
    df = make_frame()
    df.loc[3, "geometry"] = "121.0245"  # missing leading 'c('
    with pytest.raises(ValueError, match="Malformed"):
        clean_step1(df)


# ------------------------------ handoff checks ------------------------------
def test_clean_step1_wrong_row_count_fails_handoff():
    with pytest.raises(AssertionError, match="731"):
        clean_step1(make_frame(730))


def test_clean_step1_duplicate_osm_id_fails_handoff():
    df = make_frame()
    df.loc[5, "osm_id"] = df.loc[4, "osm_id"]
    with pytest.raises(AssertionError, match="osm_id"):
        clean_step1(df)


# ------------------------- real data (the handoff file) -------------------------
@pytest.mark.skipif(not STEP1_CSV.exists(), reason="data/interim/fac_step1.csv not present")
def test_real_fac_step1_handoff_contract():
    df = pd.read_csv(STEP1_CSV)
    assert df.shape == (731, 9)
    assert list(df.columns) == EXPECTED_COLUMNS
    assert df[["lon", "lat"]].notna().all().all()
    assert not df["osm_id"].duplicated().any()


@pytest.mark.skipif(not STEP1_CSV.exists(), reason="data/interim/fac_step1.csv not present")
def test_real_fac_step1_coordinates_mostly_inside_ncr():
    """Step 1 still holds the 3 'San Juan Batangas' rows (lat ~13.82);
    Member 2 removes them in Step 2, so up to 3 outliers are expected here."""
    df = pd.read_csv(STEP1_CSV)
    inside = df["lon"].between(120.90, 121.15) & df["lat"].between(14.35, 14.80)
    assert (~inside).sum() <= 3