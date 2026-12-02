from __future__ import annotations

import re
import numpy as np
import pandas as pd


CATEGORIES_7 = [
    "Pharmacy",
    "Hospital",
    "Dental",
    "Laboratory/diagnostic",
    "Specialty clinic",
    "General clinic",
    "Other/unclassified",
]

SPECIALTY_HEALTHCARE_TERMS = (
    "psychotherapist",
    "speech_therapist",
    "occupational_therapist",
    "physiotherapist",
    "dialysis",
    "rehabilitation",
    "alternative",
    "birthing_centre",
    "birthing_center",
    "midwife",
    "ent",
    "ear;nose_&_throat",
    "otorhinolaryngology",
)

NON_GENERAL_SPECIALTIES = (
    "cardiology",
    "dermatology",
    "endocrinology",
    "gastroenterology",
    "geriatrics",
    "gynaecology",
    "gynecology",
    "hematology",
    "hepatology",
    "infectious_diseases",
    "nephrology",
    "neurology",
    "obstetrics",
    "oncology",
    "ophthalmology",
    "optometry",
    "orthodontics",
    "orthopedics",
    "orthopaedics",
    "otolaryngology",
    "pediatrics",
    "paediatrics",
    "pedia",
    "plastic_surgery",
    "podiatry",
    "psychiatry",
    "pulmonology",
    "rheumatology",
    "surgery",
    "urology",
)


def _clean_tag_series(df: pd.DataFrame, col: str) -> pd.Series:
    """Return a lowercase, whitespace-normalized string Series for safe tag matching."""
    if col not in df.columns:
        return pd.Series("", index=df.index, dtype="string")
    s = df[col].fillna("").astype(str).str.strip().str.lower()
    s = s.where(s != "na", "")
    s = s.str.replace(r"\s+", " ", regex=True)
    return s


def _contains_any(series: pd.Series, terms: tuple[str, ...]) -> pd.Series:
    """Return boolean mask where series contains any term as a token/substring."""
    if not terms:
        return pd.Series(False, index=series.index, dtype=bool)
    pattern = "|".join(re.escape(t) for t in terms)
    return series.str.contains(pattern, regex=True, na=False)


def classify_facility_category(df: pd.DataFrame) -> pd.Series:
    """Assign mutually exclusive facility_category in strict priority order (1 to 7)."""
    amenity = _clean_tag_series(df, "amenity")
    healthcare = _clean_tag_series(df, "healthcare")
    speciality = _clean_tag_series(df, "healthcare.speciality")

    # Initialize all rows to Rule 7 default, then apply Rules 6 -> 1 so higher
    # priority rules overwrite lower priority matches cleanly, OR use explicit masks.
    category = pd.Series("Other/unclassified", index=df.index, dtype="object")

    # Rule 6: General clinic
    m_general = (
        _contains_any(amenity, ("clinic", "doctors", "health_post"))
        | _contains_any(
            healthcare,
            ("clinic", "doctor", "centre", "center", "community_health_worker"),
        )
        | (healthcare == "yes")
    )
    category = np.where(m_general, "General clinic", category)

    # Rule 5: Specialty clinic
    m_specialty = _contains_any(healthcare, SPECIALTY_HEALTHCARE_TERMS) | (
        _contains_any(speciality, NON_GENERAL_SPECIALTIES)
        & ~_contains_any(speciality, ("general", "general_practice", "family_medicine"))
    )
    category = np.where(m_specialty, "Specialty clinic", category)

    # Rule 4: Laboratory/diagnostic
    m_lab = _contains_any(healthcare, ("laboratory", "blood_donation")) | _contains_any(
        speciality, ("radiology", "blood_check")
    )
    category = np.where(m_lab, "Laboratory/diagnostic", category)

    # Rule 3: Dental
    m_dental = (
        _contains_any(amenity, ("dentist", "dentistry"))
        | _contains_any(healthcare, ("dentist", "dentistry"))
        | _contains_any(speciality, ("dentist", "dentistry"))
    )
    category = np.where(m_dental, "Dental", category)

    # Rule 2: Hospital
    m_hospital = _contains_any(amenity, ("hospital",)) | _contains_any(
        healthcare, ("hospital",)
    )
    category = np.where(m_hospital, "Hospital", category)

    # Rule 1: Pharmacy (highest priority; includes e.g. "pharmacy; restaurant")
    m_pharmacy = _contains_any(amenity, ("pharmacy",)) | _contains_any(
        healthcare, ("pharmacy",)
    )
    category = np.where(m_pharmacy, "Pharmacy", category)

    return pd.Series(category, index=df.index, name="facility_category")


def map_service_group(facility_category: pd.Series) -> pd.Series:
    """Map 7-category classification into service_group for RQ1-RQ3."""
    mapping = {
        "Pharmacy": "Pharmacy",
        "General clinic": "Clinic",
        "Specialty clinic": "Clinic",
        "Dental": "Clinic",
        "Hospital": "Hospital",
        "Laboratory/diagnostic": "Laboratory/diagnostic",
        "Other/unclassified": "Other/unclassified",
    }
    return facility_category.map(mapping).fillna("Other/unclassified")


if __name__ == "__main__":
    # Quick smoke test in VS Code (Ctrl+F5 / Run Python File)
    test_df = pd.DataFrame(
        {
            "amenity": ["pharmacy", "clinic", None, "dentist", "hospital", None],
            "healthcare": [
                "pharmacy; restaurant",
                None,
                "laboratory",
                None,
                None,
                "physiotherapist",
            ],
            "healthcare.speciality": [None, None, None, None, None, None],
        }
    )
    out = test_df.copy()
    out["facility_category"] = classify_facility_category(out)
    out["service_group"] = map_service_group(out["facility_category"])
    print(out[["amenity", "healthcare", "facility_category", "service_group"]])