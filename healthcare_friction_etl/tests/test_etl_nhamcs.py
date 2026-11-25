import pandas as pd
import pytest

import etl_nhamcs as etl


def tiny_raw():
    """5 visits covering every special case."""
    rows = [
        # wait, lov, arrtime, immedr, lwbs
        (10, 100, 1030, 3, 0),   # normal
        (-9, 90, 1200, -8, 0),   # blank wait, unknown triage
        (-7, 60, -9, 0, 1),      # not seen, no arrival time, LWBS
        (200, 50, 2359, 5, 0),   # wait longer than visit -> flagged
        (5, -9, 15, 1, 0),       # unknown length of visit
    ]
    df = pd.DataFrame(rows, columns=["WAITTIME", "LOV", "ARRTIME", "IMMEDR", "LWBS"])
    n = len(df)
    df["case_key"] = [f"nhamcs:2019:1:{i}" for i in range(n)]
    df["survey_year"] = 2019
    for col, val in {"HOSPCODE": 1, "PATCODE": 0, "VMONTH": 3, "VDAYR": 2, "AGE": 40,
                     "SEX": 1, "ATTPHYS": 1, "NURSEPR": 0, "PHYSASST": 0,
                     "PATWT": 100.5, "CSTRATM": 1, "CPSUM": 1}.items():
        df[col] = val
    df["PATCODE"] = range(n)
    for col in etl.FLAG_COLS:
        if col not in df:
            df[col] = 0
    return df


def test_negative_codes_become_null_with_status():
    out = etl.transform(tiny_raw())
    assert out["wait_minutes"].isna().tolist() == [False, True, True, False, False]
    assert out["wait_status"].tolist() == [
        "reported", "blank", "not_seen_by_listed_provider", "reported", "reported"]
    assert out["arrival_time_hhmm"].isna().tolist() == [False, False, True, False, False]
    assert out["length_of_visit_min"].isna().tolist() == [False, False, False, False, True]


def test_wait_longer_than_visit_is_flagged_not_dropped():
    out = etl.transform(tiny_raw())
    assert len(out) == 5
    assert out["wait_exceeds_visit"].tolist() == [False, False, False, True, False]
    assert pd.isna(out.loc[3, "wait_minutes_eligible"])


def test_triage_unknown_codes_are_not_levels():
    out = etl.transform(tiny_raw())
    assert out["triage_level"].isna().tolist() == [False, True, True, False, False]
    assert out["triage_status"].tolist() == [
        "triaged", "unknown_or_blank", "other_code_check_codebook", "triaged", "triaged"]


def test_early_departure_flags():
    out = etl.transform(tiny_raw())
    assert out["any_early_departure"].tolist() == [False, False, True, False, False]
    assert out.loc[2, "outcome_status"] == "early_departure_recorded"


def test_check_catches_duplicate_case_key():
    raw = tiny_raw()
    out = etl.transform(raw)
    out.loc[1, "case_key"] = out.loc[0, "case_key"]
    assert "case_key is not unique" in etl.check(raw, out)


@pytest.mark.skipif(not etl.RAW_FILE.exists(), reason="real data not present")
def test_real_data_passes_all_checks():
    raw = etl.extract()
    out = etl.transform(raw)
    assert etl.check(raw, out) == []
    assert int(out["lwbs"].sum()) == 933
    assert int(out["any_early_departure"].sum()) == 2283
