import pandas as pd
import pytest
from src.acquisition import load_raw_facilities
from src.step1_coords import parse_split_coordinates, clean_step1


def make_valid_row(**overrides) -> dict:
    """Helper returning a single valid raw facility record."""
    row = {
        "osm_id": 123456789,
        "osm_type": "nodes",
        "name": "  Mercury Drug  ",
        "name.en": "Mercury Drug EN",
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
        "geometry": "c(121.0245",
        "Unnamed: 15": "14.5547)",
    }
    row.update(overrides)
    return row


def test_parse_split_coordinates_normal():
    """Valid R-style c(lon and lat) strings parse cleanly to float64."""
    df = pd.DataFrame([make_valid_row()])
    parsed = parse_split_coordinates(df)
    assert "lon" in parsed.columns and "lat" in parsed.columns
    assert "geometry" not in parsed.columns and "Unnamed: 15" not in parsed.columns
    assert parsed["lon"].iloc[0] == pytest.approx(121.0245)
    assert parsed["lat"].iloc[0] == pytest.approx(14.5547)
    assert str(parsed["lon"].dtype) == "float64"
    assert str(parsed["lat"].dtype) == "float64"


@pytest.mark.parametrize(
    "bad_geom,bad_lat",
    [
        ("121.0245", "14.5547)"),       # missing 'c(' prefix
        ("c(121.0245", "14.5547"),       # missing ')' suffix
        ("c(not_a_num", "14.5547)"),     # non-numeric longitude
        ("c(121.0245", "bad_lat)"),      # non-numeric latitude
    ],
)
def test_parse_split_coordinates_malformed_raises(bad_geom, bad_lat):
    """Malformed coordinate strings must raise ValueError instead of failing silently."""
    df = pd.DataFrame([make_valid_row(**{"geometry": bad_geom, "Unnamed: 15": bad_lat})])
    with pytest.raises(ValueError):
        parse_split_coordinates(df)


def test_clean_step1_empty_input_raises():
    """Empty DataFrame passed to clean_step1 must raise ValueError."""
    empty_df = pd.DataFrame()
    with pytest.raises(ValueError, match="empty"):
        clean_step1(empty_df)


def test_clean_step1_name_backfill_and_whitespace():
    """Blank 'name' values backfill from 'name.en' and whitespace is trimmed."""
    rows = [make_valid_row(osm_id=i, name="   ", **{"name.en": "  St. Luke Clinic  "}) for i in range(731)]
    df = pd.DataFrame(rows)
    cleaned = clean_step1(df)
    assert cleaned["name"].iloc[0] == "St. Luke Clinic"
    assert cleaned["addr.city"].iloc[0] == "Makati"


def test_invalid_lgu_name_flagged():
    """Out-of-NCR LGU names (e.g., San Juan Batangas) are detectable against canonical 17 NCR LGUs."""
    canonical_ncr_lgus = {
        "Caloocan", "Las Piñas", "Makati", "Malabon", "Mandaluyong",
        "Manila", "Marikina", "Muntinlupa", "Navotas", "Parañaque",
        "Pasay", "Pasig", "Quezon City", "San Juan", "Taguig",
        "Valenzuela", "Pateros",
    }
    df = pd.DataFrame([make_valid_row(**{"addr.city": "San Juan Batangas"})])
    invalid = df[~df["addr.city"].str.strip().isin(canonical_ncr_lgus)]
    assert len(invalid) == 1


def test_live_raw_acquisition_and_step1_pipeline():
    """Integration test verifying the actual 731-row raw dataset produces the exact (731, 9) schema."""
    raw_df = load_raw_facilities("data/raw/ncr_health_facilities_raw.csv")
    step1_df = clean_step1(raw_df)
    assert step1_df.shape == (731, 9)
    assert step1_df["lon"].isna().sum() == 0
    assert step1_df["lat"].isna().sum() == 0
    assert step1_df["osm_id"].duplicated().sum() == 0