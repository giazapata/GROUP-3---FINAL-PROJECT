"""Step 2: LGU standardization, Batangas filtering, and blank-city imputation."""

from pathlib import Path
import pandas as pd
from src.spatial_utils import flag_embo_border, in_ncr_bounds, nearest_labeled_lgu

try:
    from src.logging_config import get_logger
except ImportError:
    import logging

    def get_logger(name: str):
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        )
        return logging.getLogger(name)
    
logger = get_logger(__name__)

# Exact 17 canonical LGU names (must match Member 3's pop_clean.csv)
CANONICAL_LGUS = {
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

# Variant mapping dictionary for raw addr.city values
LGU_VARIANT_MAP = {
    "Caloocan City": "Caloocan",
    "Las Pinas": "Las Piñas",
    "Makati City": "Makati",
    "Malate, Manila": "Manila",
    "Muntinlupa City": "Muntinlupa",
    "Paranaque": "Parañaque",
    "Parañaque City": "Parañaque",
    "Pasay City": "Pasay",
    "Pasig City": "Pasig",
    "Holy Spirit Quezon City": "Quezon City",
    "Kamuning, Quezon City": "Quezon City",
    "Galas, Quezon City": "Quezon City",
    "San Juan, Metro Manila": "San Juan",
    "Taguig City": "Taguig",
}

# Search keywords for parsing addr.full (ordered to avoid partial-match ambiguity)
ADDR_FULL_KEYWORDS = [
    ("quezon city", "Quezon City"),
    ("las piñas", "Las Piñas"),
    ("las pinas", "Las Piñas"),
    ("parañaque", "Parañaque"),
    ("paranaque", "Parañaque"),
    ("mandaluyong", "Mandaluyong"),
    ("muntinlupa", "Muntinlupa"),
    ("valenzuela", "Valenzuela"),
    ("caloocan", "Caloocan"),
    ("marikina", "Marikina"),
    ("san juan", "San Juan"),
    ("malabon", "Malabon"),
    ("navotas", "Navotas"),
    ("pateros", "Pateros"),
    ("makati", "Makati"),
    ("taguig", "Taguig"),
    ("pasig", "Pasig"),
    ("pasay", "Pasay"),
    ("manila", "Manila"),
]


def _extract_lgu_from_addr_full(addr_full):
    """Return canonical LGU if found in addr.full, else None."""
    if pd.isna(addr_full):
        return None
    text = str(addr_full).lower()
    text_clean = text.replace("metro manila", "")
    for keyword, canonical in ADDR_FULL_KEYWORDS:
        if keyword in text_clean:
            return canonical
    return None


def standardize_lgu(df: pd.DataFrame) -> pd.DataFrame:
    """Clean, filter, and impute LGU names for the NCR facilities dataset."""
    out = df.copy()
    logger.info("Starting Step 2 LGU standardization on %d rows.", len(out))

    # 1. Copy addr.city into lgu and initialize provenance column
    out["lgu"] = out["addr.city"].astype("object")
    out["lgu_method"] = "original"

    # 2. Remove the 3 out-of-NCR "San Juan Batangas" rows (731 -> 728)
    batangas_mask = out["lgu"].astype(str).str.strip().str.lower() == "san juan batangas"
    removed_count = int(batangas_mask.sum())
    out = out.loc[~batangas_mask].copy().reset_index(drop=True)
    logger.info("Removed %d out-of-NCR Batangas rows; %d rows remaining.", removed_count, len(out))

    # 3. Verify "Filinvest" by coordinates (Muntinlupa/Alabang area) before assigning
    filinvest_mask = out["lgu"] == "Filinvest"
    if filinvest_mask.any():
        fil_rows = out.loc[filinvest_mask]
        in_muntinlupa = (
            (fil_rows["lon"] >= 121.01)
            & (fil_rows["lon"] <= 121.06)
            & (fil_rows["lat"] >= 14.37)
            & (fil_rows["lat"] <= 14.45)
        )
        if not in_muntinlupa.all():
            raise ValueError("Filinvest row coordinates fall outside Muntinlupa bounds.")
        out.loc[filinvest_mask, "lgu"] = "Muntinlupa"
        out.loc[filinvest_mask, "lgu_method"] = "variant_map"

    # 4. Apply variant mapping dictionary
    variant_mask = out["lgu"].isin(LGU_VARIANT_MAP.keys())
    out.loc[variant_mask, "lgu"] = out.loc[variant_mask, "lgu"].map(LGU_VARIANT_MAP)
    out.loc[variant_mask, "lgu_method"] = "variant_map"
    logger.info("Standardized %d LGU variant entries.", int((out["lgu_method"] == "variant_map").sum()))

    # 5. Impute blank cities: Tier 1 (addr.full) -> Tier 2/3 (nearest neighbor)
    missing_mask = out["lgu"].isna() | (out["lgu"].astype(str).str.strip() == "")
    if missing_mask.any():
        parsed = out.loc[missing_mask, "addr.full"].apply(_extract_lgu_from_addr_full)
        found_idx = parsed.dropna().index
        out.loc[found_idx, "lgu"] = parsed.loc[found_idx]
        out.loc[found_idx, "lgu_method"] = "addr_full"
        logger.info("Imputed %d blank cities from addr.full.", len(found_idx))

    still_missing = out["lgu"].isna() | (out["lgu"].astype(str).str.strip() == "")
    if still_missing.any():
        labeled = out.loc[~still_missing]
        unlabeled = out.loc[still_missing]
        imputed = nearest_labeled_lgu(
            unlabeled[["lon", "lat"]].to_numpy(),
            labeled[["lon", "lat"]].to_numpy(),
            labeled["lgu"].to_numpy(),
        )
        out.loc[still_missing, "lgu"] = imputed
        out.loc[still_missing, "lgu_method"] = "nearest_neighbor"
        logger.info("Imputed %d blank cities via nearest_neighbor.", int(still_missing.sum()))

    # 6. Assert all points are in NCR bounds and flag EMBO border points
    if not in_ncr_bounds(out["lon"], out["lat"]).all():
        raise ValueError("One or more facilities fall outside NCR bounding box.")
    out["embo_border_flag"] = flag_embo_border(out["lon"], out["lat"])
    logger.info("Flagged %d facilities in the Makati-Taguig EMBO border zone.", int(out["embo_border_flag"].sum()))

    # 7. Drop raw address columns and run handoff assertions
    out = out.drop(columns=["addr.city", "addr.full"])

    assert len(out) == 728, f"Expected 728 rows, got {len(out)}"
    assert out["lgu"].isna().sum() == 0, "Null values remain in lgu column."
    unknown_lgus = set(out["lgu"].unique()) - CANONICAL_LGUS
    assert not unknown_lgus, f"Non-canonical LGUs found: {unknown_lgus}"

    logger.info("Step 2 handoff assertions passed (728 rows, 0 null LGUs).")
    return out


def run_step2(
    input_path: str = "data/interim/fac_step1.csv",
    output_path: str = "data/interim/fac_step2.csv",
) -> pd.DataFrame:
    """Load Step 1 output, run LGU standardization, and save Step 2 output."""
    df = pd.read_csv(input_path)
    result = standardize_lgu(df)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)
    logger.info("Saved Step 2 output to %s.", output_path)
    return result


if __name__ == "__main__":
    run_step2()