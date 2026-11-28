import pandas as pd
import pytest

import etl_pcr as etl


def tiny_events():
    return pd.DataFrame({
        "event_key": ["pcr:a:2", "pcr:a:3", "pcr:a:4"],
        "process_key": ["pcr:a"] * 3,
        "source_document": [2, 3, 4],
        "activity": [None, " Wait for plate validation ", "Wait for plate validation"],
        "activity_id": ["external", "a1", "a1"],
        "activity_instance": [None, "x1", "x1"],
        "lifecycle": ["unknown", "start", "complete"],
        "engine_transition": ["state/change", "activity/calling", "activity/receiving"],
        "process_state": ["ready", None, None],
        "timestamp_utc": ["2023-04-11 10:04:23.462000+00:00",
                          "2023-04-11 10:04:25+00:00",          # no fraction (shorter format)
                          "2023-04-11 12:04:25.500000+00:00"],
    })


def test_mixed_timestamp_formats_parse_to_utc():
    out = etl.transform_events(tiny_events())
    assert out["timestamp_utc"].isna().sum() == 0
    assert str(out["timestamp_utc"].dt.tz) == "UTC"


def test_activity_trimmed_and_instance_flag():
    out = etl.transform_events(tiny_events())
    assert out["activity"].tolist()[1:] == ["Wait for plate validation"] * 2
    assert out["has_activity_instance"].tolist() == [False, True, True]


def test_interval_elapsed_recomputed():
    raw = pd.DataFrame({
        "process_key": ["pcr:a"], "process_kind": ["sample"], "parent_process_key": [None],
        "activity_instance": ["x1"], "activity": ["Wait for plate validation"],
        "start_event_key": ["pcr:a:3"], "end_event_key": ["pcr:a:4"],
        "start_time": ["2023-04-11 10:04:25+00:00"],
        "end_time": ["2023-04-11 12:04:25.500000+00:00"],
        "explicit_wait_activity": [True], "metric_semantics": ["m"],
    })
    out = etl.transform_intervals(raw)
    assert out.loc[0, "elapsed_minutes"] == pytest.approx(120.0083333)
    assert bool(out.loc[0, "is_wait_activity"]) is True


def test_engine_abandoned_flag():
    raw = pd.DataFrame({
        "process_key": ["pcr:a", "pcr:b"], "process_uuid": ["a", "b"],
        "process_kind": ["sample", "sample"], "parent_process_key": [None, None],
        "trace_name": ["t", "t"], "trace_instance": [1, 2], "index_instance_id": [1, 2],
        "index_line": [1, 2], "source_file": ["f", "f"],
        "last_recorded_engine_state": ["finished", "abandoned"],
        "first_event_utc": ["2023-04-11 10:00:00+00:00"] * 2,
        "last_event_utc": ["2023-04-11 11:00:00+00:00"] * 2,
    })
    out = etl.transform_processes(raw)
    assert out["engine_abandoned"].tolist() == [False, True]
    assert out["log_span_minutes"].tolist() == [60.0, 60.0]


@pytest.mark.skipif(not (etl.PROCESSES_FILE.exists() and etl.EVENTS_FILE.exists()
                         and etl.INTERVALS_FILE.exists()), reason="real data not present")
def test_real_data_passes_all_checks():
    rp, re_, ri = etl.extract()
    p, e, i = etl.transform_processes(rp), etl.transform_events(re_), etl.transform_intervals(ri)
    assert etl.check(rp, re_, ri, p, e, i) == []
    waits = i[i["activity"] == "Wait for plate validation"]["elapsed_minutes"]
    assert len(waits) == 6081
    assert waits.median() == pytest.approx(165.11, abs=0.01)
