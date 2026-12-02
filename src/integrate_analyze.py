from __future__ import annotations

import numpy as np
import pandas as pd


def compute_per_10k_and_quartiles(
    df: pd.DataFrame,
    count_col: str,
    pop_col: str = "pop_2024",
    per_10k_col: str | None = None,
    quartile_col: str | None = None,
) -> pd.DataFrame:
    """Compute facilities per 10,000 population and quartile labels (Q1 to Q4)."""
    out = df.copy()
    metric_prefix = count_col[:-2] if count_col.endswith("_n") else count_col
    per_10k_col = per_10k_col or f"{metric_prefix}_per_10k"
    quartile_col = quartile_col or f"{metric_prefix}_quartile"

    pop_safe = out[pop_col].replace(0, np.nan)
    out[per_10k_col] = (out[count_col] / pop_safe) * 10000.0

    # Use rank(method="first") so qcut handles small or tied samples cleanly
    ranks = out[per_10k_col].rank(method="first")
    out[quartile_col] = pd.qcut(ranks, q=4, labels=["Q1", "Q2", "Q3", "Q4"])
    return out


def fit_ols_facility_on_pop(
    df: pd.DataFrame,
    y_col: str,
    x_col: str = "pop_2024",
    prefix: str | None = None,
) -> tuple[pd.DataFrame, dict[str, float | str]]:
    """Fit simple OLS (y = b0 + b1 * x) and add predicted, residual, and std residual cols."""
    out = df.copy()
    prefix = prefix or (y_col[:-2] if y_col.endswith("_n") else y_col)

    x = out[x_col].to_numpy(dtype=float)
    y = out[y_col].to_numpy(dtype=float)

    design_matrix = np.column_stack([np.ones_like(x), x])
    beta, _, _, _ = np.linalg.lstsq(design_matrix, y, rcond=None)
    intercept, slope = float(beta[0]), float(beta[1])

    y_pred = design_matrix @ beta
    resid = y - y_pred

    # Residual standard error using degrees of freedom (n - 2 for intercept and slope)
    n = len(y)
    dof = max(n - 2, 1)
    rss = float(np.sum(resid**2))
    rse = float(np.sqrt(rss / dof)) if rss > 0 else 0.0
    std_resid = resid / rse if rse > 0 else np.zeros_like(resid)

    tss = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = float(1.0 - (rss / tss)) if tss > 0 else np.nan

    out[f"{prefix}_pred"] = y_pred
    out[f"{prefix}_resid"] = resid
    out[f"{prefix}_std_resid"] = std_resid

    model_summary: dict[str, float | str] = {
        "y_col": y_col,
        "x_col": x_col,
        "intercept": intercept,
        "slope": slope,
        "rse": rse,
        "r_squared": r_squared,
    }
    return out, model_summary

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


LOW_COVERAGE_LGUS = {"Navotas", "Malabon", "Caloocan"}
EXPECTED_NCR_POP_SUM = 14_001_751


def compute_per_10k_and_quartiles(
    df: pd.DataFrame,
    count_col: str,
    pop_col: str = "pop_2024",
    per_10k_col: str | None = None,
    quartile_col: str | None = None,
) -> pd.DataFrame:
    """Compute facilities per 10,000 population and quartile labels (Q1 to Q4)."""
    out = df.copy()
    metric_prefix = count_col[:-2] if count_col.endswith("_n") else count_col
    per_10k_col = per_10k_col or f"{metric_prefix}_per_10k"
    quartile_col = quartile_col or f"{metric_prefix}_quartile"

    pop_safe = out[pop_col].replace(0, np.nan)
    out[per_10k_col] = (out[count_col] / pop_safe) * 10000.0

    # Use rank(method="first") so qcut handles small or tied samples cleanly
    ranks = out[per_10k_col].rank(method="first")
    out[quartile_col] = pd.qcut(ranks, q=4, labels=["Q1", "Q2", "Q3", "Q4"])
    return out


def fit_ols_facility_on_pop(
    df: pd.DataFrame,
    y_col: str,
    x_col: str = "pop_2024",
    prefix: str | None = None,
) -> tuple[pd.DataFrame, dict[str, float | str]]:
    """Fit simple OLS (y = b0 + b1 * x) and add predicted, residual, and std residual cols."""
    out = df.copy()
    prefix = prefix or (y_col[:-2] if y_col.endswith("_n") else y_col)

    x = out[x_col].to_numpy(dtype=float)
    y = out[y_col].to_numpy(dtype=float)

    design_matrix = np.column_stack([np.ones_like(x), x])
    beta, _, _, _ = np.linalg.lstsq(design_matrix, y, rcond=None)
    intercept, slope = float(beta[0]), float(beta[1])

    y_pred = design_matrix @ beta
    resid = y - y_pred

    # Residual standard error using degrees of freedom (n - 2 for intercept and slope)
    n = len(y)
    dof = max(n - 2, 1)
    rss = float(np.sum(resid**2))
    rse = float(np.sqrt(rss / dof)) if rss > 0 else 0.0
    std_resid = resid / rse if rse > 0 else np.zeros_like(resid)

    tss = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = float(1.0 - (rss / tss)) if tss > 0 else np.nan

    out[f"{prefix}_pred"] = y_pred
    out[f"{prefix}_resid"] = resid
    out[f"{prefix}_std_resid"] = std_resid

    model_summary: dict[str, float | str] = {
        "y_col": y_col,
        "x_col": x_col,
        "intercept": intercept,
        "slope": slope,
        "rse": rse,
        "r_squared": r_squared,
    }
    return out, model_summary


def aggregate_facilities_by_lgu(fac_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate service_group and 7-category facility counts per LGU."""
    service_counts = (
        fac_df.groupby("lgu")["service_group"]
        .value_counts()
        .unstack(fill_value=0)
    )
    cat_counts = (
        fac_df.groupby("lgu")["facility_category"]
        .value_counts()
        .unstack(fill_value=0)
    )

    agg = pd.DataFrame(index=sorted(fac_df["lgu"].dropna().unique()))
    agg.index.name = "lgu"

    agg["pharmacy_n"] = service_counts.get("Pharmacy", 0)
    agg["clinic_n"] = service_counts.get("Clinic", 0)

    cat_col_map = {
        "General clinic": "general_n",
        "Specialty clinic": "specialty_n",
        "Dental": "dental_n",
        "Hospital": "hospital_n",
        "Laboratory/diagnostic": "lab_n",
        "Other/unclassified": "other_n",
    }
    for src_cat, dest_col in cat_col_map.items():
        agg[dest_col] = cat_counts.get(src_cat, 0)

    count_cols = [
        "pharmacy_n",
        "clinic_n",
        "general_n",
        "specialty_n",
        "dental_n",
        "hospital_n",
        "lab_n",
        "other_n",
    ]
    agg[count_cols] = agg[count_cols].fillna(0).astype(int)
    agg["total_n"] = (
        agg[["general_n", "specialty_n", "dental_n", "hospital_n", "lab_n", "other_n"]]
        .sum(axis=1)
        .astype(int)
    )
    return agg.reset_index()


def compute_service_mix_shares(df: pd.DataFrame) -> pd.DataFrame:
    """Compute RQ3 category percentage shares and other_share per LGU."""
    out = df.copy()
    denom = out["total_n"].replace(0, np.nan)
    share_map = {
        "general_n": "general_share",
        "specialty_n": "specialty_share",
        "dental_n": "dental_share",
        "hospital_n": "hospital_share",
        "lab_n": "lab_share",
        "other_n": "other_share",
        "pharmacy_n": "pharmacy_share",
        "clinic_n": "clinic_share",
    }
    for count_col, share_col in share_map.items():
        out[share_col] = (out[count_col] / denom).fillna(0.0)
    return out


def run_integrate_analyze(
    fac_clean_path: str | Path = "data/processed/fac_clean.csv",
    pop_clean_path: str | Path = "data/interim/pop_clean.csv",
    out_path: str | Path = "data/processed/lgu_master.csv",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Integrate fac_clean.csv and pop_clean.csv into lgu_master.csv and return quartile cross-tab."""
    fac_file = Path(fac_clean_path)
    pop_file = Path(pop_clean_path)
    if not fac_file.exists():
        raise FileNotFoundError(f"Missing fac_clean input: {fac_file}")
    if not pop_file.exists():
        raise FileNotFoundError(f"Waiting for Member 3 output: {pop_file} not found.")

    fac_df = pd.read_csv(fac_file)
    pop_df = pd.read_csv(pop_file)

    # Drop name, lon, and lat before final LGU analysis
    fac_df = fac_df.drop(columns=["name", "lon", "lat"], errors="ignore")

    assert pop_df["lgu"].nunique() == len(pop_df), "pop_clean.csv must have unique lgu keys"
    agg_df = aggregate_facilities_by_lgu(fac_df)

    # 1-to-1 left join onto pop_clean.csv on lgu
    master = pop_df.merge(agg_df, on="lgu", how="left", validate="1:1")

    fill_zero_cols = [
        "pharmacy_n",
        "clinic_n",
        "general_n",
        "specialty_n",
        "dental_n",
        "hospital_n",
        "lab_n",
        "other_n",
        "total_n",
    ]
    for col in fill_zero_cols:
        master[col] = master[col].fillna(0).astype(int)

    # RQ1: Densities per 10k and quartiles
    master = compute_per_10k_and_quartiles(master, "pharmacy_n")
    master = compute_per_10k_and_quartiles(master, "clinic_n")

    # RQ2: OLS regressions on pop_2024
    master, _ = fit_ols_facility_on_pop(master, "pharmacy_n", x_col="pop_2024")
    master, _ = fit_ols_facility_on_pop(master, "clinic_n", x_col="pop_2024")

    # RQ3: Category percentage shares and quartile cross-tabulation
    master = compute_service_mix_shares(master)
    quartile_crosstab = pd.crosstab(
        master["pharmacy_quartile"],
        master["clinic_quartile"],
        rownames=["pharmacy_quartile"],
        colnames=["clinic_quartile"],
    )

    # Flag under-mapped LGUs
    master["low_coverage_flag"] = master["lgu"].isin(LOW_COVERAGE_LGUS)

    # Final validation assertions
    assert len(master) == 17, f"Expected 17 LGU rows, got {len(master)}"
    assert master["pop_2024"].sum() == EXPECTED_NCR_POP_SUM, (
        f"Expected pop_2024 sum {EXPECTED_NCR_POP_SUM}, got {master['pop_2024'].sum()}"
    )
    assert master["total_n"].sum() == len(fac_df), (
        f"Expected total_n sum {len(fac_df)}, got {master['total_n'].sum()}"
    )

    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    master.to_csv(out_file, index=False)
    return master, quartile_crosstab