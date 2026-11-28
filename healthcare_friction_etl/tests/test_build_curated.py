import pandas as pd
import pytest

import build_curated as bc
import etl_mimic
import etl_nhamcs
import etl_opd
import etl_pcr

FILES = [etl_nhamcs.RAW_FILE, etl_mimic.RAW_FILE, etl_opd.EVENTS_FILE, etl_opd.VISITS_FILE,
         etl_opd.LINEAGE_FILE, etl_pcr.PROCESSES_FILE, etl_pcr.EVENTS_FILE, etl_pcr.INTERVALS_FILE]
pytestmark = pytest.mark.skipif(not all(f.exists() for f in FILES), reason="real data not present")


@pytest.fixture(scope="module")
def tables():
    nh = etl_nhamcs.transform(etl_nhamcs.extract())
    mi = etl_mimic.transform(etl_mimic.extract())
    re_, rv, rl = etl_opd.extract()
    ev, vi, li = etl_opd.transform_events(re_), etl_opd.transform_visits(rv), etl_opd.transform_lineage(rl)
    iv = etl_pcr.transform_intervals(etl_pcr.extract()[2])
    return bc.build_all(nh, mi, ev, vi, li, iv)


def test_fact_ed_visits_has_both_sources(tables):
    f = tables["fact_ed_visits"]
    assert len(f) == 66_573 + 222
    assert f["case_key"].is_unique
    assert f["source_system"].value_counts().to_dict() == {"nhamcs": 66_573, "mimic_demo": 222}
    assert int(f["early_departure"].sum()) == 2_283 + 5


def test_ed_waits_match_step1_summary(tables):
    k = tables["kpi_ed_by_year"].set_index("survey_year")
    assert k["median_wait_minutes"].astype(float).round(1).tolist() == [15.0, 11.0, 14.0, 14.0]
    assert float(k.loc[2019, "p95_wait_minutes"]) == pytest.approx(158.6, abs=0.1)
    assert k["visits_with_valid_wait"].tolist() == [16369, 12974, 13870, 13272]


def test_opd_tables(tables):
    assert len(tables["fact_opd_stage_intervals"]) == 67_909
    cov = tables["kpi_opd_coverage"].set_index("stage")["appointments_with_stage_recorded"]
    assert cov["lab"] == 6_370 and cov["imaging"] == 5_323 and cov["pharmacy"] == 108
    assert cov["appointment"] == 49_912


def test_lab_bottleneck_is_plate_validation_wait(tables):
    k = tables["kpi_lab_activity"]
    row = k[(k["activity"] == "Wait for plate validation")].iloc[0]
    assert row["n"] == 6_081
    assert row["median_minutes"] == pytest.approx(165.11, abs=0.01)


def test_documentation_tables(tables):
    assert len(tables["dim_source"]) == 4
    assert len(tables["question_coverage"]) == 6
    assert all(isinstance(df, pd.DataFrame) and len(df) > 0 for df in tables.values())
