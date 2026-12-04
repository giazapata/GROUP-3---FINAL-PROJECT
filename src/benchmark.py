"""Runtime benchmark: vectorized NumPy vs pure-Python nested loops (Member 5).

Two operations that the pipeline relies on are compared over the facility
coordinates (728 rows after Member 2's Step 2):

1. Pairwise distance matrix        (used for nearest-neighbour LGU imputation)
2. Close-pair count within 0.0003 deg in both lon and lat
                                   (used for the ~30 m spatial deduplication)

Each pair of implementations is checked for numerical equivalence with
``np.allclose`` / exact equality before any timing is reported.

Run:  python -m src.benchmark
"""
from __future__ import annotations

import argparse
import logging
import math
import statistics
import time
from pathlib import Path
from typing import Callable, Optional, Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

TOLERANCE_DEG = 0.0003  # ~30 m, same threshold as dedup_classify.py


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
def load_coordinates(
    csv_path: Optional[str] = None, n: int = 728, seed: int = 42
) -> Tuple[np.ndarray, np.ndarray]:
    """Return (lon, lat) float arrays.

    Reads ``lon``/``lat`` from ``csv_path`` (e.g. data/interim/fac_step2.csv)
    if it exists, otherwise generates ``n`` random points inside the NCR
    bounding box so the benchmark still runs on mock data.
    """
    if csv_path and Path(csv_path).exists():
        df = pd.read_csv(csv_path, usecols=["lon", "lat"]).dropna()
        if df.empty:
            raise ValueError(f"No usable lon/lat rows in {csv_path}")
        logger.info("Loaded %d real coordinates from %s", len(df), csv_path)
        return df["lon"].to_numpy(float), df["lat"].to_numpy(float)
    if n <= 0:
        raise ValueError("n must be positive")
    logger.warning("Using %d synthetic coordinates (no CSV found)", n)
    rng = np.random.default_rng(seed)
    return rng.uniform(120.90, 121.15, n), rng.uniform(14.35, 14.80, n)


# --------------------------------------------------------------------------
# Operation 1: pairwise distance matrix
# --------------------------------------------------------------------------
def pairwise_dist_numpy(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Vectorized n x n Euclidean distance (degrees) via broadcasting."""
    dlon = lon[:, None] - lon[None, :]
    dlat = lat[:, None] - lat[None, :]
    return np.sqrt(dlon ** 2 + dlat ** 2)


def pairwise_dist_loop(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Pure-Python nested-loop version of the same matrix."""
    lon_l, lat_l = lon.tolist(), lat.tolist()
    n = len(lon_l)
    out = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            out[i][j] = math.sqrt((lon_l[i] - lon_l[j]) ** 2 + (lat_l[i] - lat_l[j]) ** 2)
    return np.array(out)


# --------------------------------------------------------------------------
# Operation 2: close-pair count (dedup-style check)
# --------------------------------------------------------------------------
def close_pairs_numpy(lon: np.ndarray, lat: np.ndarray, tol: float = TOLERANCE_DEG) -> int:
    """Count pairs i<j within ``tol`` degrees in BOTH lon and lat (vectorized)."""
    close = (np.abs(lon[:, None] - lon[None, :]) <= tol) & (
        np.abs(lat[:, None] - lat[None, :]) <= tol
    )
    return int(np.triu(close, k=1).sum())


def close_pairs_loop(lon: np.ndarray, lat: np.ndarray, tol: float = TOLERANCE_DEG) -> int:
    """Pure-Python nested-loop count of the same pairs."""
    lon_l, lat_l = lon.tolist(), lat.tolist()
    n, count = len(lon_l), 0
    for i in range(n):
        for j in range(i + 1, n):
            if abs(lon_l[i] - lon_l[j]) <= tol and abs(lat_l[i] - lat_l[j]) <= tol:
                count += 1
    return count


# --------------------------------------------------------------------------
# Timing
# --------------------------------------------------------------------------
def time_callable(func: Callable, *args, repeats: int = 5) -> dict:
    """Time ``func(*args)`` ``repeats`` times with time.perf_counter.

    Returns the last result plus min / median / mean seconds.
    """
    if repeats < 1:
        raise ValueError("repeats must be >= 1")
    times, result = [], None
    for _ in range(repeats):
        start = time.perf_counter()
        result = func(*args)
        times.append(time.perf_counter() - start)
    return {
        "result": result,
        "min_s": min(times),
        "median_s": statistics.median(times),
        "mean_s": statistics.fmean(times),
    }


def run_benchmark(
    csv_path: Optional[str] = None, n: int = 728, repeats: int = 5, seed: int = 42
) -> dict:
    """Run both comparisons, verify equivalence, and return the results."""
    lon, lat = load_coordinates(csv_path, n=n, seed=seed)
    size = len(lon)

    pairs = {
        "Pairwise distance matrix": (pairwise_dist_numpy, pairwise_dist_loop, "allclose"),
        "Close-pair count (<=0.0003 deg)": (close_pairs_numpy, close_pairs_loop, "equal"),
    }
    rows = []
    for name, (fast, slow, check) in pairs.items():
        t_fast = time_callable(fast, lon, lat, repeats=repeats)
        t_slow = time_callable(slow, lon, lat, repeats=repeats)
        if check == "allclose":
            same = bool(np.allclose(t_fast["result"], t_slow["result"]))
        else:
            same = t_fast["result"] == t_slow["result"]
        if not same:
            raise AssertionError(f"{name}: NumPy and loop results differ")
        rows.append({
            "operation": name,
            "numpy_median_s": t_fast["median_s"],
            "loop_median_s": t_slow["median_s"],
            "numpy_min_s": t_fast["min_s"],
            "loop_min_s": t_slow["min_s"],
            "speedup": t_slow["median_s"] / t_fast["median_s"],
            "equivalent": same,
        })
        logger.info("%s: speedup %.1fx", name, rows[-1]["speedup"])
    return {"n_points": size, "repeats": repeats, "rows": rows,
            "real_data": bool(csv_path and Path(csv_path).exists())}


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------
def write_report(results: dict, out_path: str = "outputs/benchmark_report.md") -> Path:
    """Write the benchmark results and discussion as a Markdown file."""
    n = results["n_points"]
    lines = [
        "# Efficiency benchmark: NumPy vs pure-Python loops",
        "",
        f"- **Input size:** {n} points ({n * n:,} point pairs); "
        f"{'real fac_step2.csv coordinates' if results['real_data'] else 'synthetic NCR coordinates'}",
        f"- **Timing method:** `time.perf_counter`, {results['repeats']} repeats, median reported",
        "- **Correctness check:** `np.allclose` (distance matrix) and exact equality (pair count)",
        "",
        "| Operation | NumPy (ms) | Python loop (ms) | Speedup | Equivalent |",
        "|---|---|---|---|---|",
    ]
    for r in results["rows"]:
        lines.append(
            f"| {r['operation']} | {r['numpy_median_s'] * 1e3:.2f} | "
            f"{r['loop_median_s'] * 1e3:.2f} | {r['speedup']:.0f}x | {r['equivalent']} |"
        )
    worst = max(r["numpy_median_s"] for r in results["rows"])
    lines += [
        "",
        "## Is optimization warranted?",
        f"The vectorized version is faster for both operations and finishes in "
        f"about {worst * 1e3:.1f} ms at n = {n}. It is kept because it is shorter, "
        "verified equivalent, and uses the NumPy broadcasting the project requires. "
        "Further optimization (KD-tree, chunking) is not warranted at this size: "
        "even the loop version completes in well under a few seconds.",
        "",
        "## Limitations",
        "- The n x n matrix uses O(n^2) memory (about "
        f"{n * n * 8 / 1e6:.1f} MB at n = {n}); much larger data would need chunking "
        "or a spatial index such as a KD-tree.",
        "- Distances are in degrees (planar), not metres; adequate for a ~30 m "
        "screening tolerance at NCR latitudes but not a geodesic calculation.",
        "- Timings depend on the machine, Python/NumPy versions, and background load; "
        "compare ratios rather than absolute times.",
        "- Only these two operations were benchmarked, not the whole pipeline.",
    ]
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Wrote %s", path)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--csv", default="data/interim/fac_step2.csv")
    parser.add_argument("--n", type=int, default=728, help="size of synthetic data if no CSV")
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--out", default="outputs/benchmark_report.md")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    results = run_benchmark(args.csv, n=args.n, repeats=args.repeats)
    print(write_report(results, args.out).read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()