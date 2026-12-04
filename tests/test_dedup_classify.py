"""Unit tests for Member 4's src/dedup_classify.py module."""

import pandas as pd
import pytest

from src.dedup_classify import (
    CATEGORIES_7,
    classify_facility_category,
    deduplicate_spatial_numpy,
    map_service_group,
)


def test_duplicate_pair_within_30m_collapsed():
    """Verify matching normalized names in the same LGU within 0.0003 deg collapse."""
    df = pd.DataFrame(
        {
            "osm_id": [101, 102, 103],
            "name": ["Mercury Drug", "  mercury   drug ", "Mercury Drug"],
            "lgu": ["Makati", "Makati", "Makati"],
            "lon": [121.0200, 121.0201, 121.0350],
            "lat": [14.5500, 14.5501, 14.5650],
        }
    )
    kept, audit = deduplicate_spatial_numpy(df, threshold_deg=0.0003)

    assert len(kept) == 2
    assert len(audit) == 1
    assert audit.iloc[0]["osm_id"] == 102
    assert bool(audit.iloc[0]["dedup_flag"]) is True


def test_multi_branch_chain_beyond_30m_kept():
    """Verify distinct branches of the same chain beyond 0.0003 deg are retained."""
    df = pd.DataFrame(
        {
            "osm_id": [201, 202, 203],
            "name": ["Watsons", "Watsons", "Watsons"],
            "lgu": ["Quezon City", "Quezon City", "Quezon City"],
            "lon": [121.0300, 121.0450, 121.0600],
            "lat": [14.6200, 14.6350, 14.6500],
        }
    )
    kept, audit = deduplicate_spatial_numpy(df, threshold_deg=0.0003)

    assert len(kept) == 3
    assert len(audit) == 0


@pytest.mark.parametrize(
    "amenity,healthcare,speciality,expected",
    [
        ("pharmacy; restaurant", "hospital", "dentist", "Pharmacy"),
        ("hospital", "laboratory", "cardiology", "Hospital"),
        ("dentist", "clinic", "pediatrics", "Dental"),
        (None, "laboratory", "general_practice", "Laboratory/diagnostic"),
        (None, "clinic", "cardiology", "Specialty clinic"),
        ("clinic", None, None, "General clinic"),
        (None, None, None, "Other/unclassified"),
    ],
)
def test_classification_priority_order(amenity, healthcare, speciality, expected):
    """Verify strict 7-category priority rules from Pharmacy (1) to Other (7)."""
    df = pd.DataFrame(
        {
            "amenity": [amenity],
            "healthcare": [healthcare],
            "healthcare.speciality": [speciality],
        }
    )
    result = classify_facility_category(df)
    assert result.iloc[0] == expected
    assert result.iloc[0] in CATEGORIES_7


def test_service_group_mapping():
    """Verify 7-category outputs map cleanly to RQ1-RQ3 service groups."""
    cats = pd.Series(CATEGORIES_7)
    groups = map_service_group(cats)
    assert list(groups) == [
        "Pharmacy",
        "Hospital",
        "Clinic",
        "Laboratory/diagnostic",
        "Clinic",
        "Clinic",
        "Other/unclassified",
    ]