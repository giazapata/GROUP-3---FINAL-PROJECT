from pathlib import Path
import logging
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def profile(df: pd.DataFrame, stage: str) -> pd.DataFrame:
    """Log row count, missing values, and dtypes for a given pipeline stage."""
    row_count = len(df)
    summary = pd.DataFrame(
        {
            "stage": stage,
            "row_count": row_count,
            "column": df.columns.astype(str),
            "dtype": df.dtypes.astype(str).values,
            "missing_count": df.isna().sum().values,
            "missing_pct": (df.isna().mean().values * 100).round(2),
        }
    )

    logger.info("=== Stage: %s | Rows: %d | Cols: %d ===", stage, row_count, df.shape[1])
    for _, r in summary.iterrows():
        logger.info(
            "  col=%s | dtype=%s | missing=%d (%.2f%%)",
            r["column"],
            r["dtype"],
            r["missing_count"],
            r["missing_pct"],
        )
    return summary


def run_audit(
    stage_paths: dict[str, str | Path],
    out_dir: str | Path = "reports/quality_audit",
) -> pd.DataFrame:
    """
    Run profile(df, stage) across stages (raw -> step1 -> step2 -> clean -> master)
    and save per-stage and combined before/after audit tables.
    """
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    profiles: list[pd.DataFrame] = []
    for stage, path in stage_paths.items():
        p = Path(path)
        if not p.exists():
            logger.warning("Skipping missing stage file for '%s': %s", stage, p)
            continue

        read_kwargs = {"header": None} if stage == "raw" else {}
        df = pd.read_csv(p, **read_kwargs)
        stage_summary = profile(df, stage)
        stage_summary.to_csv(out_path / f"audit_{stage}.csv", index=False)
        profiles.append(stage_summary)

    if not profiles:
        return pd.DataFrame()

    combined = pd.concat(profiles, ignore_index=True)
    combined.to_csv(out_path / "audit_all_stages.csv", index=False)

    # Save concise before/after stage-level comparison table
    before_after = (
        combined.groupby("stage", sort=False)
        .agg(
            row_count=("row_count", "first"),
            col_count=("column", "count"),
            total_missing=("missing_count", "sum"),
        )
        .reset_index()
    )
    before_after.to_csv(out_path / "audit_before_after.csv", index=False)
    return before_after


if __name__ == "__main__":
    stages = {
        "raw": "data/raw/ncr_population_annual_pgr_raw.csv",
        "step1": "data/interim/step1.csv",
        "step2": "data/interim/step2.csv",
        "clean": "data/clean/pop_clean.csv",
        "master": "data/clean/master.csv",
    }
    run_audit(stages)