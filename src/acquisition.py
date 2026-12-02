from pathlib import Path
import pandas as pd

EXPECTED_FACILITIES_COLS = [
    "osm_id", "osm_type", "name", "name.en", "name.fil",
    "amenity", "building", "healthcare", "healthcare.speciality",
    "operator.type", "capacity.persons", "addr.full", "addr.city",
    "source", "geometry", "Unnamed: 15",
]


def load_raw_facilities(filepath: str | Path = "data/raw/ncr_health_facilities_raw.csv") -> pd.DataFrame:
    """Load the raw NCR health facilities CSV, handling the unquoted R c(lon, lat) comma split."""
    path = Path(filepath)
    if not path.is_file():
        raise FileNotFoundError(f"Raw facilities file not found at: {path}")

    # Read header separately to handle the extra split coordinate field cleanly
    with open(path, encoding="utf-8") as f:
        header = [h.strip().strip('"') for h in f.readline().rstrip("\r\n").split(",")]

    if len(header) == 15:
        col_names = header + ["Unnamed: 15"]
        df = pd.read_csv(path, skiprows=1, names=col_names, index_col=False)
    else:
        df = pd.read_csv(path, index_col=False)

    if df.empty:
        raise ValueError("Loaded facilities dataset is empty.")

    missing_cols = [col for col in EXPECTED_FACILITIES_COLS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns in facilities CSV: {missing_cols}")

    assert len(df) == 731, f"Expected 731 raw facility rows, got {len(df)}"
    return df


def load_raw_population(filepath: str | Path = "data/raw/ncr_population_annual_pgr_raw.csv") -> pd.DataFrame:
    """Load the raw PSA 2024 population CSV as an unedited snapshot."""
    path = Path(filepath)
    if not path.is_file():
        raise FileNotFoundError(f"Raw population file not found at: {path}")

    df = pd.read_csv(path, header=None)
    if df.empty:
        raise ValueError("Loaded population dataset is empty.")
    return df