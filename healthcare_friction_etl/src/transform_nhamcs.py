import sys
from pathlib import Path

import pandas as pd

RAW_PATH = "data/raw/nhamcs_visits.csv.gz"
OUT_FOLDER = "data/processed"


def extract(path):
    df = pd.read_csv(path)
    print(f"rows: {df.shape[0]}, columns: {df.shape[1]}")
    return df


def transform(df):
    out = df.copy()

    for c in ["NODISP", "LWBS", "LBTC", "LEFTAMA"]:
        out[c] = out[c].astype("int8")

    out["left_without_being_seen"] = out["LWBS"] == 1

    out["wait_status"] = "reported"
    out.loc[out["WAITTIME"] == -9, "wait_status"] = "blank"
    out.loc[out["WAITTIME"] == -7, "wait_status"] = "not_seen_by_listed_provider"
    
    return out


def check(raw, out):
    problems = []

    if len(out) != len(raw):
        problems.append("rows changed during transform")

    if not out["case_key"].is_unique:
        problems.append("case_key is not unique")

    if (out["wait_minutes_reported"] < 0).any():
        problems.append("negative wait found")

    return problems


def load(out, folder):
    Path(folder).mkdir(parents=True, exist_ok=True)
    path = Path(folder) / "nhamcs_visits.parquet"
    out.to_parquet(path, index=False)
    print(f"wrote {len(out)} rows to {path}")
    return path


def main():
    raw = extract(RAW_PATH)
    out = transform(raw)
    problems = check(raw, out)
    if problems:
        for p in problems:
            print("CHECK FAILED:", p)
        sys.exit(1)
    load(out, OUT_FOLDER)


if __name__ == "__main__":
    main()