from pathlib import Path
import re
import pandas as pd


def clean_lgu_name(name: str) -> str:
    """Strip footnote digits, 'CITY OF' prefix, and 'CITY' suffix; apply Title Case while preserving ñ."""
    s = str(name).strip()
    s = re.sub(r"\s*\d+\s*$", "", s)
    s = re.sub(r"^CITY\s+OF\s+", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s+CITY$", "", s, flags=re.IGNORECASE)
    return s.strip().title()


def clean_population(
    raw_path: str | Path = "data/raw/ncr_population_annual_pgr_raw.csv",
    out_path: str | Path = "data/clean/pop_clean.csv",
) -> pd.DataFrame:
    df = pd.read_csv(raw_path, header=None, encoding="utf-8")

    # 1. Slice from NATIONAL CAPITAL REGION (NCR) through PATEROS and drop blank separator rows
    start_idx = df[df[0].astype(str).str.strip() == "NATIONAL CAPITAL REGION (NCR)"].index[0]
    end_idx = df[df[0].astype(str).str.strip() == "PATEROS"].index[0]
    df = df.loc[start_idx:end_idx].dropna(how="all").reset_index(drop=True)

    # 2. Keep only LGU name (col 0) and 1-Jul-24 population (col 5), renamed to lgu and pop_2024
    df = df[[0, 5]].rename(columns={0: "lgu", 5: "pop_2024"})

    # 5. Strip commas and cast pop_2024 to int64
    df["pop_2024"] = (
        df["pop_2024"]
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.strip()
        .astype("int64")
    )

    # 3. Verify the 17 LGU rows sum to 14,001,751, then remove the NCR total row
    ncr_mask = df["lgu"].str.strip() == "NATIONAL CAPITAL REGION (NCR)"
    ncr_total = int(df.loc[ncr_mask, "pop_2024"].iloc[0])
    df = df.loc[~ncr_mask].reset_index(drop=True)

    assert len(df) == 17, f"Expected 17 LGUs, got {len(df)}"
    assert df["pop_2024"].sum() == 14_001_751 == ncr_total, (
        f"Sum mismatch: LGUs={df['pop_2024'].sum()}, NCR row={ncr_total}"
    )

    # 4. Standardize LGU names (keeps ñ in Las Piñas and Parañaque)
    df["lgu"] = df["lgu"].apply(clean_lgu_name)

    # 6. Handoff assertions
    assert len(df) == 17, f"Expected 17 rows, got {len(df)}"
    assert not df.isna().any().any(), "Unexpected nulls found in cleaned population table"
    assert df["pop_2024"].dtype == "int64", f"Expected int64, got {df['pop_2024'].dtype}"
    assert df["pop_2024"].sum() == 14_001_751, f"Sum mismatch: {df['pop_2024'].sum()}"

    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_file, index=False, encoding="utf-8")
    return df


if __name__ == "__main__":
    cleaned = clean_population(
        raw_path="ncr_population_annual_pgr_raw.csv",
        out_path="pop_clean.csv",
    )
    print(cleaned.to_string(index=False))