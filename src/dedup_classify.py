from __future__ import annotations

import re
import numpy as np
import pandas as pd

from pathlib import Path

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

def normalize_facility_name(series: pd.Series) -> pd.Series:
    """Create a lowercase, whitespace-trimmed name helper column (empty string for missing/NA)."""
    cleaned = series.fillna("").astype(str).str.strip().str.lower()
    cleaned = cleaned.where(cleaned != "na", "")
    return cleaned.str.replace(r"\s+", " ", regex=True)


def deduplicate_spatial_numpy(
    df: pd.DataFrame,
    threshold_deg: float = 0.0003,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Flag duplicate pairs using vectorized NumPy coordinate differences when two rows share:
      1) exact same non-empty normalized name,
      2) same lgu, and
      3) |lon_i - lon_j| <= threshold_deg AND |lat_i - lat_j| <= threshold_deg (~30m).

    Retains one record per duplicate pair, returns removed records in an audit table
    with `dedup_flag=True`, and preserves distinct chain branches and unnamed rows.
    """
    out = df.copy().reset_index(drop=True)
    out["norm_name"] = normalize_facility_name(out["name"])
    out["lgu_clean"] = out["lgu"].fillna("").astype(str).str.strip()

    lon = out["lon"].to_numpy(dtype=np.float64)
    lat = out["lat"].to_numpy(dtype=np.float64)
    names = out["norm_name"].to_numpy(dtype=object)
    lgus = out["lgu_clean"].to_numpy(dtype=object)

    # Vectorized pairwise coordinate deltas: shape (n, n)
    dlon = np.abs(lon[:, None] - lon[None, :])
    dlat = np.abs(lat[:, None] - lat[None, :])
    within_box = (dlon <= threshold_deg) & (dlat <= threshold_deg)

    # Require non-empty normalized name and matching LGU
    has_name = (names[:, None] != "") & (names[None, :] != "")
    same_name = has_name & (names[:, None] == names[None, :])

    has_lgu = (lgus[:, None] != "") & (lgus[None, :] != "")
    same_lgu = has_lgu & (lgus[:, None] == lgus[None, :])

    # Upper triangle (i < j) avoids self-comparisons and symmetric double-counting
    pair_matrix = np.triu(within_box & same_name & same_lgu, k=1)

    is_duplicate = np.zeros(len(out), dtype=bool)
    duplicate_of = np.full(len(out), -1, dtype=int)

    for i in range(len(out)):
        if is_duplicate[i]:
            continue
        for j in np.where(pair_matrix[i])[0]:
            if not is_duplicate[j]:
                is_duplicate[j] = True
                duplicate_of[j] = i

    out["dedup_flag"] = is_duplicate
    out["duplicate_of_idx"] = np.where(is_duplicate, duplicate_of, np.nan)

    audit_df = out[out["dedup_flag"]].copy()
    kept_df = (
        out[~out["dedup_flag"]]
        .drop(columns=["norm_name", "lgu_clean", "dedup_flag", "duplicate_of_idx"])
        .copy()
    )
    return kept_df, audit_df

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

FAC_CLEAN_COLS = [
    "osm_id",
    "name",
    "lgu",
    "lon",
    "lat",
    "facility_category",
    "service_group",
]


def run_dedup_classify(
    step2_path: str | Path = "data/interim/fac_step2.csv",
    out_path: str | Path = "data/processed/fac_clean.csv",
    audit_path: str | Path = "data/processed/dedup_audit.csv",
    threshold_deg: float = 0.0003,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run spatial deduplication, 7-category classification, and service_group mapping."""
    step2_file = Path(step2_path)
    if not step2_file.exists():
        raise FileNotFoundError(
            f"Waiting for Member 2 output: {step2_file} not found."
        )

    df = pd.read_csv(step2_file)
    kept_df, audit_df = deduplicate_spatial_numpy(df, threshold_deg=threshold_deg)

    kept_df["facility_category"] = classify_facility_category(kept_df)
    kept_df["service_group"] = map_service_group(kept_df["facility_category"])

    fac_clean = kept_df[FAC_CLEAN_COLS].copy()
    assert fac_clean["facility_category"].notna().all(), "Null facility_category found"
    assert fac_clean["service_group"].notna().all(), "Null service_group found"
    assert fac_clean["lgu"].notna().all(), "Null lgu found in fac_clean"

    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    fac_clean.to_csv(out_file, index=False)

    audit_file = Path(audit_path)
    audit_file.parent.mkdir(parents=True, exist_ok=True)
    audit_df.to_csv(audit_file, index=False)

    return fac_clean, audit_df