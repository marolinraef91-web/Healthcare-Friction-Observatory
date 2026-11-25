import pandas as pd
import pytest

import etl_mimic as etl


def tiny_raw():
    return pd.DataFrame({
        "subject_id": [1, 1, 2],
        "stay_id": [10, 11, 12],
        "hadm_id": [100.0, None, 102.0],
        "intime": ["2125-03-19 12:00:00", "2125-03-20 08:00:00", "2130-01-01 00:00:00"],
        "outtime": ["2125-03-19 14:30:00", "2125-03-20 08:45:00", "2130-01-01 06:00:00"],
        "gender": ["F", "F", "M"],
        "race": ["WHITE", "WHITE", "BLACK"],
        "arrival_transport": ["WALK IN", "AMBULANCE", "WALK IN"],
        "disposition": ["ADMITTED", "LEFT WITHOUT BEING SEEN", "HOME"],
        "case_key": ["m:10", "m:11", "m:12"],
        "patient_key": ["p:1", "p:1", "p:2"],
    })


def test_minutes_and_flags():
    out = etl.transform(tiny_raw())
    assert out["ed_stay_minutes"].tolist() == [150.0, 45.0, 360.0]
    assert out["has_hospital_admission_link"].tolist() == [True, False, True]
    assert out["early_departure"].tolist() == [False, True, False]
    assert out["disposition_code"].tolist() == ["admitted", "left_without_being_seen", "home"]


def test_check_catches_exit_before_entry():
    raw = tiny_raw()
    raw.loc[0, "outtime"] = "2125-03-19 11:00:00"
    out = etl.transform(raw)
    assert "exit before entry" in etl.check(raw, out)


@pytest.mark.skipif(not etl.RAW_FILE.exists(), reason="real data not present")
def test_real_data_passes_all_checks():
    raw = etl.extract()
    out = etl.transform(raw)
    assert etl.check(raw, out) == []
    assert int(out["early_departure"].sum()) == 5
