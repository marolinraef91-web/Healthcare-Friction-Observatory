"""ETL for CDC NHAMCS ED visits (2019-2022): raw -> processed.

Input : data/raw/nhamcs_visits.csv.gz  (Step 1 prepared table)
Output: data/processed/nhamcs/survey_year=YYYY/*.parquet

Rules:
  * negative codes (-9, -8, -7) are not values -> null, with a status column
    that keeps the reason (the original column is not carried over)
  * nothing is dropped; questionable rows are flagged
  * columns renamed to snake_case with explicit types
"""
import numpy as np
import pandas as pd

from common import PROCESSED_DIR, RAW_DIR, fail_if, negative_to_null, write_parquet

RAW_FILE = RAW_DIR / "nhamcs_visits.csv.gz"
EXPECTED_ROWS = 66_573

FLAG_COLS = ["NODISP", "LWBS", "LBTC", "LEFTAMA", "NOFU", "RETRNED", "RETREFFU",
             "DOA", "DIEDED", "TRANNH", "TRANPSYC", "TRANOTH", "ADMITHOS",
             "OBSHOS", "OBSDIS", "OTHDISP"]


def extract(path=RAW_FILE):
    df = pd.read_csv(path)
    print(f"[nhamcs] read {df.shape[0]:,} rows, {df.shape[1]} columns")
    return df


def transform(raw):
    out = pd.DataFrame(index=raw.index)

    # identity
    out["case_key"] = raw["case_key"]
    out["source_system"] = "nhamcs"
    out["survey_year"] = raw["survey_year"].astype("int16")
    out["hospital_code"] = raw["HOSPCODE"].astype("int32")
    out["patient_code"] = raw["PATCODE"].astype("int32")

    # when
    out["visit_month"] = raw["VMONTH"].astype("int8")
    out["visit_weekday"] = raw["VDAYR"].astype("int8")
    arrival = negative_to_null(raw["ARRTIME"])
    out["arrival_time_hhmm"] = arrival.astype("Int16")
    out["arrival_hour"] = (arrival // 100).astype("Int8")

    # waiting and length of visit (minutes)
    out["wait_minutes"] = negative_to_null(raw["WAITTIME"]).astype("Float64")
    out["wait_status"] = np.select(
        [raw["WAITTIME"] == -9, raw["WAITTIME"] == -7],
        ["blank", "not_seen_by_listed_provider"],
        default="reported",
    )
    out["length_of_visit_min"] = negative_to_null(raw["LOV"]).astype("Float64")
    out["wait_exceeds_visit"] = (
        (out["wait_minutes"] > out["length_of_visit_min"]).fillna(False).astype(bool)
    )
    out["wait_minutes_eligible"] = out["wait_minutes"].where(~out["wait_exceeds_visit"])

    # patient
    out["age"] = raw["AGE"].astype("int16")
    out["sex_code"] = raw["SEX"].astype("int8")  # code kept as-is; see NHAMCS codebook
    in_scale = raw["IMMEDR"].between(1, 5)
    out["triage_level"] = raw["IMMEDR"].where(in_scale).astype("Int8")
    out["triage_status"] = np.select(
        [in_scale, raw["IMMEDR"].isin([-9, -8])],
        ["triaged", "unknown_or_blank"],
        default="other_code_check_codebook",  # codes 0 and 7
    )

    # who saw the patient
    out["attending_physician_seen"] = raw["ATTPHYS"].eq(1)
    out["nurse_practitioner_seen"] = raw["NURSEPR"].eq(1)
    out["physician_assistant_seen"] = raw["PHYSASST"].eq(1)

    # disposition checkboxes (0/1), lower-cased names
    for col in FLAG_COLS:
        out[col.lower()] = raw[col].astype("int8")

    # derived outcome
    early = out[["lwbs", "lbtc", "leftama"]].eq(1)
    out["any_early_departure"] = early.any(axis=1)
    out["departure_flag_overlap"] = early.sum(axis=1) > 1
    out["outcome_status"] = np.select(
        [out["nodisp"].eq(1), out["any_early_departure"]],
        ["unknown_disposition", "early_departure_recorded"],
        default="no_early_departure_recorded",
    )

    # survey design (needed for weighted estimates later)
    out["patient_weight"] = raw["PATWT"].astype("float64")
    out["strata"] = raw["CSTRATM"].astype("int32")
    out["psu"] = raw["CPSUM"].astype("int32")
    return out


def check(raw, out):
    problems = []

    if len(out) != len(raw):
        problems.append("row count changed during transform")
    if len(raw) != EXPECTED_ROWS:
        problems.append(f"raw has {len(raw):,} rows, expected {EXPECTED_ROWS:,}")
    if not out["case_key"].is_unique:
        problems.append("case_key is not unique")

    # sentinel handling must match the raw counts exactly
    for status, code in [("blank", -9), ("not_seen_by_listed_provider", -7)]:
        if (out["wait_status"] == status).sum() != (raw["WAITTIME"] == code).sum():
            problems.append(f"wait_status '{status}' count differs from raw {code}")
    if out["wait_minutes"].isna().sum() != (raw["WAITTIME"] < 0).sum():
        problems.append("wait_minutes nulls differ from negative WAITTIME rows")

    for col in ["wait_minutes", "length_of_visit_min", "arrival_time_hhmm"]:
        if (out[col] < 0).any():
            problems.append(f"negative values left in {col}")

    for col in [c.lower() for c in FLAG_COLS]:
        if not out[col].isin([0, 1]).all():
            problems.append(f"{col} has values other than 0/1")

    if not out["age"].between(0, 120).all():
        problems.append("age outside 0-120")

    # cross-check against the Step 1 columns when they exist
    if "wait_minutes_eligible" in raw:
        a = out["wait_minutes_eligible"].astype("float64").to_numpy()
        b = raw["wait_minutes_eligible"].astype("float64").to_numpy()
        if not np.allclose(a, b, equal_nan=True):
            problems.append("wait_minutes_eligible differs from Step 1 output")
    if "any_early_departure_recorded" in raw:
        if out["any_early_departure"].sum() != raw["any_early_departure_recorded"].sum():
            problems.append("early departure count differs from Step 1 output")
    return problems


def load(out):
    return write_parquet(out, PROCESSED_DIR, "nhamcs", partition_cols=["survey_year"])


def main():
    raw = extract()
    out = transform(raw)
    fail_if(check(raw, out), "nhamcs")
    load(out)


if __name__ == "__main__":
    main()
