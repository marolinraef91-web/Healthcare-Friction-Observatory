"""ETL for HospitalOPD (outpatient stages): raw -> processed.

Inputs (Step 1 prepared tables):
    data/raw/opd_events.csv.gz         one row per recorded stage (appointment,
                                       prescription, lab, imaging, pharmacy)
    data/raw/opd_visits.csv.gz         one row per appointment
    data/raw/opd_event_lineage.csv.gz  link back to the original source rows
Outputs:
    data/processed/opd_events/activity=<stage>/*.parquet
    data/processed/opd_visits/part-0.parquet
    data/processed/opd_event_lineage/part-0.parquet

Rules:
  * nothing is dropped; ambiguous / negative / malformed rows keep their flags
  * end_raw is kept so unparseable end times can still be inspected
  * elapsed_minutes is a recorded interval, NOT a verified queue wait
  * clock is local time with unspecified timezone
"""
import numpy as np
import pandas as pd

from common import PROCESSED_DIR, RAW_DIR, fail_if, write_parquet

EVENTS_FILE = RAW_DIR / "opd_events.csv.gz"
VISITS_FILE = RAW_DIR / "opd_visits.csv.gz"
LINEAGE_FILE = RAW_DIR / "opd_event_lineage.csv.gz"
EXPECTED = {"events": 123_976, "visits": 49_912, "lineage": 148_698}
TS_FORMAT = "%Y-%m-%d %H:%M:%S"


def extract():
    events = pd.read_csv(EVENTS_FILE, low_memory=False)
    visits = pd.read_csv(VISITS_FILE)
    lineage = pd.read_csv(LINEAGE_FILE)
    print(f"[opd] read events={len(events):,} visits={len(visits):,} lineage={len(lineage):,}")
    return events, visits, lineage


def transform_events(raw):
    out = pd.DataFrame(index=raw.index)
    out["event_key"] = raw["event_key"]
    out["case_key"] = raw["case_key"]            # null when the visit link is ambiguous
    out["patient_key"] = raw["patient_key"]
    out["source_system"] = "opd"
    out["activity"] = raw["activity"].str.strip()
    out["source_natural_id"] = raw["source_natural_id"].astype("int64")
    out["source_row"] = raw["source_row"].astype("int64")

    start = pd.to_datetime(raw["start_time"], format=TS_FORMAT, errors="coerce")
    end = pd.to_datetime(raw["end_time"], format=TS_FORMAT, errors="coerce")
    out["start_time"] = start
    out["start_date"] = start.dt.date
    out["start_hour"] = start.dt.hour.astype("Int8")
    out["end_time"] = end
    out["end_raw"] = raw["end_raw"]
    out["end_status"] = np.select(
        [out["activity"] == "appointment", end.notna(), raw["end_raw"].notna()],
        ["not_applicable", "recorded", "unparseable"],
        default="missing",
    )

    minutes = (end - start).dt.total_seconds() / 60
    out["negative_interval"] = (minutes < 0).fillna(False).astype(bool)
    out["elapsed_minutes"] = minutes.where(minutes >= 0)

    for col in ["ambiguous_visit_link", "multiple_payload_variants",
                "precedes_linked_appointment", "eligible_interval_summary"]:
        out[col] = raw[col].astype(bool)
    out["resource_key"] = raw["resource_key"]
    out["source_label"] = raw["source_label"].str.strip()
    out["metric_semantics"] = raw["metric_semantics"]
    return out


def transform_visits(raw):
    out = pd.DataFrame(index=raw.index)
    out["case_key"] = raw["case_key"]
    out["patient_key"] = raw["patient_key"]
    out["source_system"] = "opd"
    out["appointment_id"] = raw["appointment_id"].astype("int64")
    out["patient_id"] = raw["patient_id"].astype("int64")
    out["appointment_start"] = pd.to_datetime(
        raw["appointment_start_datetime"], format="%m/%d/%Y %H:%M", errors="coerce")
    out["recorded_flow_codes"] = raw["recorded_flow_codes"].astype("str")
    return out


def transform_lineage(raw):
    out = raw.copy()
    out["source_row"] = out["source_row"].astype("int64")
    out["source_natural_id"] = out["source_natural_id"].astype("int64")
    return out


def check(raw_events, raw_visits, raw_lineage, events, visits, lineage):
    problems = []
    for name, df, n in [("events", events, len(raw_events)), ("visits", visits, len(raw_visits)),
                        ("lineage", lineage, len(raw_lineage))]:
        if len(df) != n:
            problems.append(f"{name}: row count changed during transform")
        if len(df) != EXPECTED[name]:
            problems.append(f"{name}: {len(df):,} rows, expected {EXPECTED[name]:,}")

    if not events["event_key"].is_unique:
        problems.append("events: event_key is not unique")
    if not visits["case_key"].is_unique:
        problems.append("visits: case_key is not unique")
    if visits["appointment_start"].isna().any():
        problems.append("visits: unparsed appointment_start")

    if events["start_time"].isna().sum() != raw_events["start_time"].isna().sum():
        problems.append("events: start_time nulls differ from raw")
    unparsed = (raw_events["end_time"].notna() & events["end_time"].isna()).sum()
    if unparsed:
        problems.append(f"events: {unparsed} end_time values failed to parse")
    if events["case_key"].isna().sum() != events["ambiguous_visit_link"].sum():
        problems.append("events: case_key nulls do not match ambiguous_visit_link")

    a = events["elapsed_minutes"].astype("float64").to_numpy()
    b = raw_events["elapsed_minutes"].astype("float64").to_numpy()
    if not np.allclose(a, b, equal_nan=True):
        problems.append("events: elapsed_minutes differs from Step 1 output")
    if (events["elapsed_minutes"] < 0).any():
        problems.append("events: negative elapsed_minutes left")
    if (events["eligible_interval_summary"] & events["elapsed_minutes"].isna()).any():
        problems.append("events: eligible interval without an elapsed time")

    if not lineage["event_key"].isin(events["event_key"]).all():
        problems.append("lineage: event_key not found in events")
    if not lineage["case_key"].isin(visits["case_key"]).all():
        problems.append("lineage: case_key not found in visits")
    return problems


def load(events, visits, lineage):
    write_parquet(events, PROCESSED_DIR, "opd_events", partition_cols=["activity"])
    write_parquet(visits, PROCESSED_DIR, "opd_visits")
    write_parquet(lineage, PROCESSED_DIR, "opd_event_lineage")


def main():
    raw_events, raw_visits, raw_lineage = extract()
    events = transform_events(raw_events)
    visits = transform_visits(raw_visits)
    lineage = transform_lineage(raw_lineage)
    print(events["end_status"].value_counts().to_string())
    fail_if(check(raw_events, raw_visits, raw_lineage, events, visits, lineage), "opd")
    load(events, visits, lineage)


if __name__ == "__main__":
    main()
