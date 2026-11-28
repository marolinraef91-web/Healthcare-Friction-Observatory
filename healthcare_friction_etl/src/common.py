"""Shared helpers for the healthcare_friction ETL pipeline.

Layers:
    data/raw        inputs exactly as received (never modified)
    data/processed  cleaned, typed, snake_case Parquet (one folder per source)
    data/curated    analysis-ready tables built from processed
"""
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
CURATED_DIR = ROOT / "data" / "curated"


def negative_to_null(series):
    """Source files use negative codes (-9 blank, -8 unknown, -7 n/a) for
    'no value'. They are not measurements, so they become missing."""
    return series.where(series >= 0)


def write_parquet(df, layer_dir, name, partition_cols=None):
    """Write df as Parquet under <layer_dir>/<name>/.

    The target folder is wiped first so re-running the pipeline never
    leaves duplicate part files (which would double the rows)."""
    target = Path(layer_dir) / name
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    if partition_cols:
        df.to_parquet(target, index=False, partition_cols=partition_cols)
    else:
        df.to_parquet(target / "part-0.parquet", index=False)
    print(f"[{name}] wrote {len(df):,} rows to {target}")
    return target


def fail_if(problems, source):
    """Stop the pipeline when any quality check failed."""
    if problems:
        for p in problems:
            print(f"[{source}] CHECK FAILED: {p}")
        raise SystemExit(1)
    print(f"[{source}] all checks passed")
