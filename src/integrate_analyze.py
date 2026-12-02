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