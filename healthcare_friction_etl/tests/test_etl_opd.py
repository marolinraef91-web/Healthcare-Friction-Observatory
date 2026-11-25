import numpy as np
import pandas as pd
import pytest

import etl_opd as etl


def tiny_events():
    return pd.DataFrame({
        "event_key": ["e1", "e2", "e3", "e4", "e5"],
        "case_key": ["opd:1", "opd:1", "opd:1", None, "opd:2"],
        "patient_key": ["opd:10"] * 5,
        "activity": ["appointment", "lab", "lab", "lab", "prescription"],
        "source_natural_id": [1, 5, 6, 7, 8],
        "source_row": [1, 2, 3, 4, 5],
        "start_time": ["2026-03-30 05:00:00", "2026-03-30 05:10:00", "2026-03-30 05:10:00",
                       "2026-03-30 05:10:00", "2026-03-30 05:05:00"],
        "end_raw": [None, "3/30/2026 7:10", "53:45.0", None, "3/30/2026 4:00"],
        "end_time": [None, "2026-03-30 07:10:00", None, None, "2026-03-30 04:00:00"],
        "ambiguous_visit_link": [False, False, False, True, False],
        "multiple_payload_variants": False,
        "precedes_linked_appointment": False,
        "eligible_interval_summary": [False, True, False, False, False],
        "resource_key": None,
        "source_label": [None, " Complete Blood Count ", None, None, None],
        "metric_semantics": "x",
        "elapsed_minutes": [np.nan, 120.0, np.nan, np.nan, np.nan],
    })


def test_end_status_and_elapsed():
    out = etl.transform_events(tiny_events())
    assert out["end_status"].tolist() == [
        "not_applicable", "recorded", "unparseable", "missing", "recorded"]
    assert out.loc[1, "elapsed_minutes"] == 120.0
    assert out["negative_interval"].tolist() == [False, False, False, False, True]
    assert pd.isna(out.loc[4, "elapsed_minutes"])      # negative interval -> no duration


def test_labels_trimmed_and_unparseable_end_kept():
    out = etl.transform_events(tiny_events())
    assert out.loc[1, "source_label"] == "Complete Blood Count"
    assert out.loc[2, "end_raw"] == "53:45.0"


def test_visit_dates_parsed():
    raw = pd.DataFrame({"case_key": ["opd:1"], "patient_key": ["opd:10"],
                        "appointment_id": [1], "patient_id": [10],
                        "appointment_start_datetime": ["3/30/2026 5:36"],
                        "recorded_flow_codes": ["2,5"]})
    out = etl.transform_visits(raw)
    assert out.loc[0, "appointment_start"] == pd.Timestamp("2026-03-30 05:36")
    assert out.loc[0, "recorded_flow_codes"] == "2,5"


@pytest.mark.skipif(not (etl.EVENTS_FILE.exists() and etl.VISITS_FILE.exists()
                         and etl.LINEAGE_FILE.exists()), reason="real data not present")
def test_real_data_passes_all_checks():
    re_, rv, rl = etl.extract()
    ev, vi, li = etl.transform_events(re_), etl.transform_visits(rv), etl.transform_lineage(rl)
    assert etl.check(re_, rv, rl, ev, vi, li) == []
    assert int(ev["eligible_interval_summary"].sum()) == 67_909
