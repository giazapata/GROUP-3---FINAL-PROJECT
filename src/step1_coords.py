from pathlib import Path
import pandas as pd
from src.acquisition import load_raw_facilities

UNUSED_COLS = [
    "building", "name.fil", "capacity.persons",
    "osm_type", "operator.type", "source",
]

FINAL_SCHEMA = [
    "osm_id", "name", "amenity", "healthcare",
    "healthcare.speciality", "addr.city", "addr.full",
    "lon", "lat",
]


def parse_split_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """Repair R-style c(lon and lat) strings into float64 lon and lat columns."""
    out = df.copy()

    if "geometry" not in out.columns or "Unnamed: 15" not in out.columns:
        raise ValueError("Missing 'geometry' or 'Unnamed: 15' columns for coordinate repair.")

    geom_str = out["geometry"].astype(str).str.strip()
    lat_str = out["Unnamed: 15"].astype(str).str.strip()

    if not geom_str.str.startswith("c(").all():
        raise ValueError("Malformed coordinate string in 'geometry': expected leading 'c('.")
    if not lat_str.str.endswith(")").all():
        raise ValueError("Malformed coordinate string in 'Unnamed: 15': expected trailing ')'.")

    try:
        out["lon"] = geom_str.str.removeprefix("c(").astype("float64")
        out["lat"] = lat_str.str.removesuffix(")").astype("float64")
    except ValueError as exc:
        raise ValueError("Failed converting parsed coordinates to float64.") from exc

    out = out.drop(columns=["geometry", "Unnamed: 15"])
    return out


def clean_step1(df: pd.DataFrame) -> pd.DataFrame:
    """Run all Member 1 cleaning, coordinate repair, name backfill, and schema checks."""
    if df.empty:
        raise ValueError("Input DataFrame to clean_step1 is empty.")

    out = df.copy()

    # 1. Drop unused columns
    out = out.drop(columns=UNUSED_COLS)

    # 2. Repair split coordinates
    out = parse_split_coordinates(out)

    # 3. Standardize text whitespace
    for col in ["name", "name.en", "addr.city"]:
        out[col] = out[col].astype("string").str.strip()
        out.loc[out[col] == "", col] = pd.NA

    # 4. Backfill blank facility names from name.en, then drop name.en
    out["name"] = out["name"].fillna(out["name.en"])
    out = out.drop(columns=["name.en"])

    # 5. Enforce strict schema order
    out = out[FINAL_SCHEMA]

    # 6. Handoff assertions
    assert out.shape == (731, 9), f"Expected shape (731, 9), got {out.shape}"
    assert out["lon"].isna().sum() == 0, "Null values found in 'lon'"
    assert out["lat"].isna().sum() == 0, "Null values found in 'lat'"
    assert out["osm_id"].duplicated().sum() == 0, "Duplicate 'osm_id' values found"

    return out


def run_step1(
    raw_path: str | Path = "data/raw/ncr_health_facilities_raw.csv",
    output_path: str | Path = "data/interim/fac_step1.csv",
) -> pd.DataFrame:
    """Execute Step 1 end-to-end and save fac_step1.csv."""
    raw_df = load_raw_facilities(raw_path)
    step1_df = clean_step1(raw_df)

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    step1_df.to_csv(out_file, index=False)
    print(f"Saved {out_file} successfully with shape {step1_df.shape}.")
    return step1_df


if __name__ == "__main__":
    run_step1()