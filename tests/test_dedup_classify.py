"""Unit tests for Member 4's src/dedup_classify.py."""

import pandas as pd
import pytest

from src.dedup_classify import classify_facilities, deduplicate_facilities


def test_duplicate_pair_within_30m_collapsed():
    """Same name, same LGU, within 0.0003 deg (~30 m) should deduplicate to 1 row."""
    df = pd.DataFrame(
        {
            "osm_id": [1, 2],
            "name": ["Mercury Drug", "mercury drug "],
            "lgu": ["Makati", "Makati"],
            "lon": [121.0200, 121.0201],
            "lat": [14.5500, 14.5501],
            "amenity": ["pharmacy", "pharmacy"],
            "healthcare": ["pharmacy", "pharmacy"],
            "healthcare.speciality": [None, None],
        }
    )
    deduped, audit = deduplicate_facilities(df)
    assert len(deduped) == 1
    assert len(audit) >= 1


def test_multi_branch_chain_beyond_30m_kept():
    """Same chain name in same LGU but > 0.0003 deg apart must stay separate."""
    df = pd.DataFrame(
        {
            "osm_id": [1, 2],
            "name": ["Watsons", "Watsons"],
            "lgu": ["Quezon City", "Quezon City"],
            "lon": [121.0300, 121.0500],
            "lat": [14.6500, 14.6600],
            "amenity": ["pharmacy", "pharmacy"],
            "healthcare": ["pharmacy", "pharmacy"],
            "healthcare.speciality": [None, None],
        }
    )
    deduped, _ = deduplicate_facilities(df)
    assert len(deduped) == 2


@pytest.mark.parametrize(
    "amenity,healthcare,speciality,expected",
    [
        ("pharmacy; restaurant", None, None, "Pharmacy"),
        ("hospital", "clinic", None, "Hospital"),
        ("dentist", "clinic", None, "Dental"),
        (None, "laboratory", None, "Laboratory"),
        ("clinic", "doctor", "cardiology", "Specialty"),
        ("clinic", "clinic", None, "General"),
        (None, None, None, "Other"),
    ],
)
def test_classification_priority_order(amenity, healthcare, speciality, expected):
    """Verify strict 7-category priority order."""
    df = pd.DataFrame(
        {
            "osm_id": [1],
            "name": ["Test Facility"],
            "lgu": ["Manila"],
            "lon": [120.98],
            "lat": [14.59],
            "amenity": [amenity],
            "healthcare": [healthcare],
            "healthcare.speciality": [speciality],
        }
    )
    classified = classify_facilities(df)
    assert classified.loc[0, "category"] == expected