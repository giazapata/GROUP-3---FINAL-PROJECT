"""Reusable figures for the NCR health-facility project (Member 5).

Input for every function is the 17-row ``lgu_master.csv`` DataFrame produced
by Member 4 (``integrate_analyze.py``). Each function validates its input,
draws one figure, optionally saves it, and returns the Matplotlib Figure.

Figures
-------
Figure 1 (RQ1): ``plot_density_ranking``      - per-10k density ranking
Figure 2 (RQ2): ``plot_population_regression`` - count vs population + OLS
Figure 3 (RQ3): ``plot_colocation_and_mix``    - quadrant scatter + service mix
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional, Sequence, Union

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

logger = logging.getLogger(__name__)

PathLike = Union[str, Path]

# Display label -> column in lgu_master.csv (order = stacking order)
CATEGORY_COLS = {
    "Pharmacy": "pharmacy_n",
    "General clinic": "general_n",
    "Specialty clinic": "specialty_n",
    "Dental": "dental_n",
    "Hospital": "hospital_n",
    "Laboratory/diagnostic": "lab_n",
    "Other/unclassified": "other_n",
}

DEFAULT_DENSITY_METRICS = (
    ("pharmacy_per_10k", "pharmacy_quartile", "Pharmacies"),
    ("clinic_per_10k", "clinic_quartile", "Clinics"),
)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def _validate(df: pd.DataFrame, required: Sequence[str], func_name: str) -> None:
    """Raise a clear error if ``df`` is not usable by ``func_name``."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"{func_name}: expected a DataFrame, got {type(df).__name__}")
    if df.empty:
        raise ValueError(f"{func_name}: input DataFrame is empty")
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{func_name}: missing required columns {missing}")


def _flags(df: pd.DataFrame) -> pd.Series:
    """Boolean low_coverage_flag; all False when the column is absent."""
    if "low_coverage_flag" in df.columns:
        return df["low_coverage_flag"].fillna(False).astype(bool)
    return pd.Series(False, index=df.index)


def _save(fig: Figure, out_path: Optional[PathLike], dpi: int) -> None:
    """Save ``fig`` to ``out_path`` (creating folders) when a path is given."""
    if out_path is None:
        return
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    logger.info("Saved figure to %s", path)


def _quartile_colors(series: pd.Series):
    """Map each quartile label to a colour. Returns (colour list, legend dict)."""
    labels = sorted(series.dropna().unique(), key=str)
    cmap = plt.get_cmap("viridis", max(len(labels), 2))
    lookup = {lab: cmap(i) for i, lab in enumerate(labels)}
    return [lookup.get(v, "grey") for v in series], lookup


# --------------------------------------------------------------------------
# Figure 1 - RQ1
# --------------------------------------------------------------------------
def plot_density_ranking(
    df: pd.DataFrame,
    out_path: Optional[PathLike] = None,
    metrics: Sequence[tuple] = DEFAULT_DENSITY_METRICS,
    figsize: tuple = (13, 7),
    dpi: int = 200,
) -> Figure:
    """Ranked lollipop charts of facilities per 10,000 residents.

    Parameters
    ----------
    df : lgu_master DataFrame.
    out_path : where to save the PNG (None = do not save).
    metrics : tuples of (rate column, quartile column, label), one per panel.
    """
    required = ["lgu"] + [c for m in metrics for c in m[:2]]
    _validate(df, required, "plot_density_ranking")

    fig, axes = plt.subplots(1, len(metrics), figsize=figsize)
    axes = np.atleast_1d(axes)
    for ax, (rate, quart, label) in zip(axes, metrics):
        d = df.sort_values(rate, ascending=True).reset_index(drop=True)
        colors, lookup = _quartile_colors(d[quart])
        y = np.arange(len(d))
        ax.hlines(y, 0, d[rate], color="lightgrey", linewidth=2, zorder=1)
        ax.scatter(d[rate], y, c=colors, s=80, zorder=3)
        ax.axvline(d[rate].median(), ls="--", color="black", lw=1)
        ax.set_yticks(y)
        ax.set_yticklabels(d["lgu"])
        ax.set_xlabel(f"{label} per 10,000 residents (2024)")
        ax.set_title(f"{label}: density ranking")
        ax.set_xlim(left=0)
        ax.grid(axis="x", alpha=0.3)
        handles = [
            Line2D([0], [0], marker="o", ls="", color=c, label=str(k))
            for k, c in lookup.items()
        ]
        handles.append(Line2D([0], [0], ls="--", color="black", label="Median"))
        ax.legend(handles=handles, title="Quartile", loc="lower right", fontsize=8)
    fig.suptitle("Pharmacy and clinic density across the 17 NCR LGUs")
    fig.tight_layout()
    _save(fig, out_path, dpi)
    return fig


# --------------------------------------------------------------------------
# Figure 2 - RQ2
# --------------------------------------------------------------------------
def plot_population_regression(
    df: pd.DataFrame,
    out_path: Optional[PathLike] = None,
    prefixes: Sequence[str] = ("pharmacy", "clinic"),
    residual_threshold: float = 1.0,
    figsize: tuple = (13, 6),
    dpi: int = 200,
) -> Figure:
    """Facility count vs population with the OLS fit and residual callouts.

    For each prefix ``p`` the columns ``p_n``, ``p_pred`` and ``p_std_resid``
    are needed. LGUs flagged ``low_coverage_flag`` are drawn as red crosses so
    they are not read as true service deserts. Unflagged LGUs with a standardized
    residual <= -``residual_threshold`` are labelled as candidate deficits.
    """
    required = ["lgu", "pop_2024"]
    for p in prefixes:
        required += [f"{p}_n", f"{p}_pred", f"{p}_std_resid"]
    _validate(df, required, "plot_population_regression")

    flag = _flags(df)
    fig, axes = plt.subplots(1, len(prefixes), figsize=figsize)
    axes = np.atleast_1d(axes)
    for ax, p in zip(axes, prefixes):
        x = df["pop_2024"] / 1e6
        y = df[f"{p}_n"]
        order = np.argsort(x.to_numpy())
        ax.plot(x.to_numpy()[order], df[f"{p}_pred"].to_numpy()[order],
                color="steelblue", lw=2, label="OLS prediction (peer benchmark)")
        ax.scatter(x[~flag], y[~flag], s=60, color="darkorange",
                   edgecolor="black", zorder=3, label="LGU")
        if flag.any():
            ax.scatter(x[flag], y[flag], s=90, marker="X", color="red",
                       zorder=4, label="Low OSM coverage (under-mapped)")
        for i in df.index:
            z = df.at[i, f"{p}_std_resid"]
            if abs(z) >= residual_threshold:
                ax.annotate(f"{df.at[i, 'lgu']} (z={z:.1f})",
                            (x[i], y[i]), textcoords="offset points",
                            xytext=(6, 6 if z >= 0 else -12), fontsize=8)
        ax.set_xlabel("Population, 1 July 2024 (millions)")
        ax.set_ylabel(f"Number of mapped {p} facilities")
        ax.set_title(f"{p.capitalize()}: count vs population")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8, loc="upper left")
    fig.suptitle("Do facility counts keep pace with population? (OLS, n = LGUs)")
    fig.tight_layout()
    _save(fig, out_path, dpi)
    return fig


# --------------------------------------------------------------------------
# Figure 3 - RQ3
# --------------------------------------------------------------------------
def service_mix_shares(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-LGU percentage share (0-100) of each of the 7 categories.

    Shares are computed from the category counts, so the result does not
    depend on how Member 4 named the percentage columns. LGUs with zero
    facilities get 0 for every share.
    """
    cols = list(CATEGORY_COLS.values())
    _validate(df, ["lgu"] + cols, "service_mix_shares")
    counts = df[cols].astype(float)
    total = counts.sum(axis=1).replace(0, np.nan)
    shares = counts.div(total, axis=0).fillna(0.0) * 100
    shares.index = df["lgu"].to_numpy()
    shares.columns = list(CATEGORY_COLS.keys())
    return shares


def plot_colocation_and_mix(
    df: pd.DataFrame,
    out_path: Optional[PathLike] = None,
    figsize: tuple = (15, 7),
    dpi: int = 200,
) -> Figure:
    """Two panels: pharmacy vs clinic density quadrants, and 7-category mix."""
    required = ["lgu", "pharmacy_per_10k", "clinic_per_10k"] + list(CATEGORY_COLS.values())
    _validate(df, required, "plot_colocation_and_mix")

    flag = _flags(df)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize,
                                   gridspec_kw={"width_ratios": [1, 1.2]})

    # Left: quadrant scatter around the medians
    mx, my = df["pharmacy_per_10k"].median(), df["clinic_per_10k"].median()
    ax1.scatter(df.loc[~flag, "pharmacy_per_10k"], df.loc[~flag, "clinic_per_10k"],
                s=60, color="darkorange", edgecolor="black", zorder=3, label="LGU")
    if flag.any():
        ax1.scatter(df.loc[flag, "pharmacy_per_10k"], df.loc[flag, "clinic_per_10k"],
                    s=90, marker="X", color="red", zorder=4,
                    label="Low OSM coverage (under-mapped)")
    ax1.axvline(mx, ls="--", color="grey")
    ax1.axhline(my, ls="--", color="grey")
    for _, r in df.iterrows():
        ax1.annotate(r["lgu"], (r["pharmacy_per_10k"], r["clinic_per_10k"]),
                     textcoords="offset points", xytext=(4, 4), fontsize=7)
    ax1.text(0.02, 0.02, "Both below median", transform=ax1.transAxes,
             fontsize=8, color="dimgrey")
    ax1.text(0.98, 0.98, "Both above median", transform=ax1.transAxes,
             fontsize=8, color="dimgrey", ha="right", va="top")
    ax1.set_xlabel("Pharmacies per 10,000 residents")
    ax1.set_ylabel("Clinics per 10,000 residents")
    ax1.set_title("Are pharmacy and clinic gaps in the same LGUs?")
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=8, loc="center right")

    # Right: 100% stacked horizontal bars
    shares = service_mix_shares(df).sort_values("Pharmacy", ascending=True)
    cmap = plt.get_cmap("tab10")
    left = np.zeros(len(shares))
    for i, cat in enumerate(shares.columns):
        ax2.barh(shares.index, shares[cat], left=left, color=cmap(i), label=cat)
        left += shares[cat].to_numpy()
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Share of mapped facilities (%)")
    ax2.set_title("Seven-category service mix by LGU")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=4, fontsize=8)

    fig.tight_layout()
    _save(fig, out_path, dpi)
    return fig


# --------------------------------------------------------------------------
# Convenience
# --------------------------------------------------------------------------
def generate_all(df: pd.DataFrame, output_dir: PathLike = "figures") -> list:
    """Create and save all three figures; return their file paths."""
    out = Path(output_dir)
    jobs = [
        (plot_density_ranking, "fig1_density_ranking.png"),
        (plot_population_regression, "fig2_population_regression.png"),
        (plot_colocation_and_mix, "fig3_colocation_service_mix.png"),
    ]
    paths = []
    for func, name in jobs:
        fig = func(df, out / name)
        plt.close(fig)
        paths.append(out / name)
    return paths


def make_mock_master(seed: int = 42) -> pd.DataFrame:
    """Build a fake 17-row lgu_master with the real schema (development only).

    Lets you build and test the plots before Member 4 delivers real data.
    """
    rng = np.random.default_rng(seed)
    lgus = ["Caloocan", "Las Piñas", "Makati", "Malabon", "Mandaluyong", "Manila",
            "Marikina", "Muntinlupa", "Navotas", "Parañaque", "Pasay", "Pasig",
            "Quezon City", "San Juan", "Taguig", "Valenzuela", "Pateros"]
    df = pd.DataFrame({"lgu": lgus})
    df["pop_2024"] = rng.integers(70_000, 3_000_000, len(lgus))
    scale = df["pop_2024"] / 1e6
    df["pharmacy_n"] = rng.poisson(30 * scale + 5)
    df["general_n"] = rng.poisson(15 * scale + 2)
    df["specialty_n"] = rng.poisson(6 * scale + 1)
    df["dental_n"] = rng.poisson(8 * scale + 1)
    df["hospital_n"] = rng.poisson(3 * scale + 1)
    df["lab_n"] = rng.poisson(3 * scale + 1)
    df["other_n"] = rng.poisson(4 * scale + 1)
    df["clinic_n"] = df["general_n"] + df["specialty_n"] + df["dental_n"]
    df["total_n"] = df[list(CATEGORY_COLS.values())].sum(axis=1)
    for p in ("pharmacy", "clinic"):
        df[f"{p}_per_10k"] = df[f"{p}_n"] / df["pop_2024"] * 10_000
        df[f"{p}_quartile"] = pd.qcut(df[f"{p}_per_10k"].rank(method="first"), 4,
                                      labels=["Q1", "Q2", "Q3", "Q4"]).astype(str)
        slope, icpt = np.polyfit(df["pop_2024"], df[f"{p}_n"], 1)
        df[f"{p}_pred"] = slope * df["pop_2024"] + icpt
        df[f"{p}_resid"] = df[f"{p}_n"] - df[f"{p}_pred"]
        df[f"{p}_std_resid"] = df[f"{p}_resid"] / df[f"{p}_resid"].std(ddof=2)
    df["low_coverage_flag"] = df["lgu"].isin(["Navotas", "Malabon", "Caloocan"])
    return df


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    master = pd.read_csv("data/processed/lgu_master.csv")
    for path in generate_all(master):
        print("Wrote", path)