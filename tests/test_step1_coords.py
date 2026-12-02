import numpy as np
import pandas as pd
import pytest

from src.step1_coords import parse_split_coordinates


def test_valid_coordinate_strings():
    """Valid R-style split coordinate strings parse into float64 lon/lat and drop raw cols."""
    df = pd.DataFrame(
        {
            "osm_id": [101, 102, 103],
            "geometry": ["c(120.9842", "c(121.0437", "  c(121.0244  "],
            "Unnamed: 15": ["14.5995)", "14.6760)", "  14.5547)  "],
        }
    )

    result = parse_split_coordinates(df)

    assert "lon" in result.columns
    assert "lat" in result.columns
    assert "geometry" not in result.columns
    assert "Unnamed: 15" not in result.columns
    assert result["lon"].dtype == np.float64
    assert result["lat"].dtype == np.float64

    assert pytest.approx(result.loc[0, "lon"], rel=1e-6) == 120.9842
    assert pytest.approx(result.loc[0, "lat"], rel=1e-6) == 14.5995
    assert pytest.approx(result.loc[1, "lon"], rel=1e-6) == 121.0437
    assert pytest.approx(result.loc[1, "lat"], rel=1e-6) == 14.6760
    assert pytest.approx(result.loc[2, "lon"], rel=1e-6) == 121.0244
    assert pytest.approx(result.loc[2, "lat"], rel=1e-6) == 14.5547


@pytest.mark.parametrize(
    "geom_val, lat_val",
    [
        ("120.9842", "14.5995)"),        # missing leading 'c('
        ("c(120.9842", "14.5995"),       # missing trailing ')'
        ("POINT(120.9842", "14.5995)"),  # wrong geometry prefix
        ("c(not_a_num", "14.5995)"),     # non-numeric longitude
        ("c(120.9842", "not_a_num)"),    # non-numeric latitude
        ("c()", ")"),                    # empty inner values
    ],
)
def test_malformed_coordinate_strings(geom_val, lat_val):
    """Malformed R-style coordinate strings raise ValueError."""
    df = pd.DataFrame(
        {
            "osm_id": [1],
            "geometry": [geom_val],
            "Unnamed: 15": [lat_val],
        }
    )

    with pytest.raises(ValueError):
        parse_split_coordinates(df)


@pytest.mark.parametrize(
    "geom_val, lat_val",
    [
        (None, "14.5995)"),
        ("c(120.9842", None),
        (np.nan, "14.5995)"),
        ("c(120.9842", np.nan),
        ("", "14.5995)"),
        ("c(120.9842", ""),
        ("   ", "   "),
    ],
)
def test_empty_and_null_coordinate_values(geom_val, lat_val):
    """Null, NaN, or blank coordinate entries raise ValueError."""
    df = pd.DataFrame(
        {
            "osm_id": [1],
            "geometry": [geom_val],
            "Unnamed: 15": [lat_val],
        }
    )

    with pytest.raises(ValueError):
        parse_split_coordinates(df)


@pytest.mark.parametrize(
    "columns",
    [
        {"osm_id": [1], "Unnamed: 15": ["14.5995)"]},   # missing 'geometry'
        {"osm_id": [1], "geometry": ["c(120.9842"]},    # missing 'Unnamed: 15'
        {"osm_id": [1], "name": ["Hospital"]},          # missing both
    ],
)
def test_missing_coordinate_columns(columns):
    """Missing 'geometry' or 'Unnamed: 15' columns raise ValueError."""
    df = pd.DataFrame(columns)

    with pytest.raises(ValueError, match="Missing 'geometry' or 'Unnamed: 15'"):
        parse_split_coordinates(df)