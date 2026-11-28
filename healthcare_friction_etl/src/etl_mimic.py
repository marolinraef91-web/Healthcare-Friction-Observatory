"""ETL for the MIMIC-IV-ED demo (222 visits): raw -> processed.

Input : data/raw/mimic_demo_visits.csv.gz  (Step 1 prepared table)
Output: data/processed/mimic/part-0.parquet

Notes:
  * MIMIC dates are de-identified (shifted into the 2100s): never compare
    them with calendar dates of other sources.
  * ed_stay_minutes is total time in the ED (exit - entry), NOT waiting time.
"""
import pandas as pd

from common import PROCESSED_DIR, RAW_DIR, fail_if, write_parquet

RAW_FILE = RAW_DIR / "mimic_demo_visits.csv.gz"
EXPECTED_ROWS = 222
EARLY_DEPARTURE = {"left_without_being_seen", "left_against_medical_advice", "eloped"}


def extract(path=RAW_FILE):
    df = pd.read_csv(path)
    print(f"[mimic] read {df.shape[0]:,} rows, {df.shape[1]} columns")
    return df


def transform(raw):
    out = pd.DataFrame(index=raw.index)
    out["case_key"] = raw["case_key"]
    out["source_system"] = "mimic_demo"
    out["patient_key"] = raw["patient_key"]
    out["subject_id"] = raw["subject_id"].astype("int64")
    out["stay_id"] = raw["stay_id"].astype("int64")
    out["hadm_id"] = raw["hadm_id"].astype("Int64")
    out["has_hospital_admission_link"] = raw["hadm_id"].notna()

    out["entry_time"] = pd.to_datetime(raw["intime"])
    out["exit_time"] = pd.to_datetime(raw["outtime"])
    out["ed_stay_minutes"] = (out["exit_time"] - out["entry_time"]).dt.total_seconds() / 60

    out["gender"] = raw["gender"]
    out["race"] = raw["race"]
    out["arrival_transport"] = raw["arrival_transport"]
    out["disposition"] = raw["disposition"]
    out["disposition_code"] = raw["disposition"].str.lower().str.replace(" ", "_")
    out["early_departure"] = out["disposition_code"].isin(EARLY_DEPARTURE)
    return out


def check(raw, out):
    problems = []
    if len(out) != len(raw):
        problems.append("row count changed during transform")
    if len(raw) != EXPECTED_ROWS:
        problems.append(f"raw has {len(raw)} rows, expected {EXPECTED_ROWS}")
    if not out["stay_id"].is_unique:
        problems.append("stay_id is not unique")
    if not out["case_key"].is_unique:
        problems.append("case_key is not unique")
    if out[["entry_time", "exit_time"]].isna().any().any():
        problems.append("unparsed entry/exit time")
    if (out["ed_stay_minutes"] < 0).any():
        problems.append("exit before entry")
    if out["has_hospital_admission_link"].sum() != raw["hadm_id"].notna().sum():
        problems.append("admission link flag differs from raw hadm_id")
    if "total_ed_stay_minutes" in raw:
        if not (out["ed_stay_minutes"] - raw["total_ed_stay_minutes"]).abs().max() < 1e-6:
            problems.append("ed_stay_minutes differs from Step 1 output")
    if "early_departure_recorded" in raw:
        if out["early_departure"].sum() != raw["early_departure_recorded"].sum():
            problems.append("early departure count differs from Step 1 output")
    return problems


def load(out):
    return write_parquet(out, PROCESSED_DIR, "mimic")


def main():
    raw = extract()
    out = transform(raw)
    fail_if(check(raw, out), "mimic")
    load(out)


if __name__ == "__main__":
    main()
