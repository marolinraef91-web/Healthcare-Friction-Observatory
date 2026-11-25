"""ETL for PCR Lab Data (laboratory workflow logs): raw -> processed.

Inputs (Step 1 prepared tables):
    data/raw/pcr_processes.csv.gz            one row per process log (6,339)
    data/raw/pcr_events.csv.gz               one row per logged event (317,905)
    data/raw/pcr_activity_intervals.csv.gz   start/complete pairs (50,309)
Outputs:
    data/processed/pcr_processes/part-0.parquet
    data/processed/pcr_events/part-0.parquet
    data/processed/pcr_activity_intervals/process_kind=<kind>/*.parquet

Notes:
  * a process is a lab workflow instance (sample / wellplate / controller),
    NOT a patient. 'abandoned' is an engine state, NOT patient dropout.
  * elapsed_minutes is workflow elapsed time, not staff busy time and not
    proof of what caused a delay.
  * all timestamps are UTC.
"""
import numpy as np
import pandas as pd

from common import PROCESSED_DIR, RAW_DIR, fail_if, write_parquet

PROCESSES_FILE = RAW_DIR / "pcr_processes.csv.gz"
EVENTS_FILE = RAW_DIR / "pcr_events.csv.gz"
INTERVALS_FILE = RAW_DIR / "pcr_activity_intervals.csv.gz"
EXPECTED = {"processes": 6_339, "events": 317_905, "intervals": 50_309}
# keep text like "NA"/"None" as text; only empty cells are missing
READ_KW = dict(keep_default_na=False, na_values=[""], low_memory=False)


def extract():
    processes = pd.read_csv(PROCESSES_FILE, **READ_KW)
    events = pd.read_csv(EVENTS_FILE, **READ_KW)
    intervals = pd.read_csv(INTERVALS_FILE, **READ_KW)
    print(f"[pcr] read processes={len(processes):,} events={len(events):,} "
          f"intervals={len(intervals):,}")
    return processes, events, intervals


def to_utc(series):
    return pd.to_datetime(series, utc=True, format="mixed")


def transform_processes(raw):
    out = pd.DataFrame(index=raw.index)
    out["process_key"] = raw["process_key"]
    out["process_uuid"] = raw["process_uuid"]
    out["source_system"] = "pcr"
    out["process_kind"] = raw["process_kind"]
    out["parent_process_key"] = raw["parent_process_key"]
    out["trace_name"] = raw["trace_name"]
    out["trace_instance"] = raw["trace_instance"].astype("int64")
    out["index_instance_id"] = raw["index_instance_id"].astype("int64")
    out["index_line"] = raw["index_line"].astype("int64")
    out["source_file"] = raw["source_file"]
    out["last_recorded_engine_state"] = raw["last_recorded_engine_state"]
    out["engine_abandoned"] = raw["last_recorded_engine_state"].eq("abandoned")
    out["first_event_utc"] = to_utc(raw["first_event_utc"])
    out["last_event_utc"] = to_utc(raw["last_event_utc"])
    out["log_span_minutes"] = (
        (out["last_event_utc"] - out["first_event_utc"]).dt.total_seconds() / 60)
    return out


def transform_events(raw):
    out = pd.DataFrame(index=raw.index)
    out["event_key"] = raw["event_key"]
    out["process_key"] = raw["process_key"]
    out["source_document"] = raw["source_document"].astype("int32")
    out["activity"] = raw["activity"].str.strip()
    out["activity_id"] = raw["activity_id"]
    out["activity_instance"] = raw["activity_instance"]
    out["has_activity_instance"] = raw["activity_instance"].notna()
    out["lifecycle"] = raw["lifecycle"]
    out["engine_transition"] = raw["engine_transition"]
    out["process_state"] = raw["process_state"]
    out["timestamp_utc"] = to_utc(raw["timestamp_utc"])
    return out


def transform_intervals(raw):
    out = pd.DataFrame(index=raw.index)
    out["process_key"] = raw["process_key"]
    out["process_kind"] = raw["process_kind"]
    out["parent_process_key"] = raw["parent_process_key"]
    out["activity_instance"] = raw["activity_instance"]
    out["activity"] = raw["activity"].str.strip()
    out["start_event_key"] = raw["start_event_key"]
    out["end_event_key"] = raw["end_event_key"]
    out["start_time"] = to_utc(raw["start_time"])
    out["end_time"] = to_utc(raw["end_time"])
    out["start_date"] = out["start_time"].dt.date
    out["start_hour"] = out["start_time"].dt.hour.astype("Int8")
    out["elapsed_minutes"] = (
        (out["end_time"] - out["start_time"]).dt.total_seconds() / 60)
    out["is_wait_activity"] = raw["explicit_wait_activity"].astype(bool)
    out["metric_semantics"] = raw["metric_semantics"]
    return out


def check(raw_p, raw_e, raw_i, processes, events, intervals):
    problems = []
    for name, df, n in [("processes", processes, len(raw_p)), ("events", events, len(raw_e)),
                        ("intervals", intervals, len(raw_i))]:
        if len(df) != n:
            problems.append(f"{name}: row count changed during transform")
        if len(df) != EXPECTED[name]:
            problems.append(f"{name}: {len(df):,} rows, expected {EXPECTED[name]:,}")

    if not processes["process_key"].is_unique:
        problems.append("processes: process_key is not unique")
    if set(processes["process_kind"]) != {"sample", "wellplate", "controller"}:
        problems.append("processes: unexpected process_kind values")
    if not events["event_key"].is_unique:
        problems.append("events: event_key is not unique")
    if events["timestamp_utc"].isna().any():
        problems.append("events: unparsed timestamp")
    if "instance_consistent" in raw_e and not raw_e["instance_consistent"].all():
        problems.append("events: some events do not match their process")
    if not events["process_key"].isin(processes["process_key"]).all():
        problems.append("events: process_key not found in processes")
    if events["activity"].isna().sum() != events["activity_instance"].isna().sum():
        problems.append("events: activity and activity_instance nulls differ")

    if intervals.duplicated(["process_key", "activity_instance"]).any():
        problems.append("intervals: duplicate (process_key, activity_instance)")
    if intervals[["start_time", "end_time"]].isna().any().any():
        problems.append("intervals: unparsed start/end time")
    if (intervals["elapsed_minutes"] < 0).any():
        problems.append("intervals: negative elapsed_minutes")
    if not np.allclose(intervals["elapsed_minutes"].to_numpy(),
                       raw_i["elapsed_minutes"].astype("float64").to_numpy(), atol=1e-6):
        problems.append("intervals: elapsed_minutes differs from Step 1 output")
    if not intervals["start_event_key"].isin(events["event_key"]).all():
        problems.append("intervals: start_event_key not found in events")
    if not intervals["end_event_key"].isin(events["event_key"]).all():
        problems.append("intervals: end_event_key not found in events")
    if not intervals["process_key"].isin(processes["process_key"]).all():
        problems.append("intervals: process_key not found in processes")
    if (raw_i["activity"].str.strip() != raw_i["end_activity"].str.strip()).any():
        problems.append("intervals: start and end activity names differ")
    return problems


def load(processes, events, intervals):
    write_parquet(processes, PROCESSED_DIR, "pcr_processes")
    write_parquet(events, PROCESSED_DIR, "pcr_events")
    write_parquet(intervals, PROCESSED_DIR, "pcr_activity_intervals",
                  partition_cols=["process_kind"])


def main():
    raw_p, raw_e, raw_i = extract()
    processes = transform_processes(raw_p)
    events = transform_events(raw_e)
    intervals = transform_intervals(raw_i)
    fail_if(check(raw_p, raw_e, raw_i, processes, events, intervals), "pcr")
    load(processes, events, intervals)


if __name__ == "__main__":
    main()
