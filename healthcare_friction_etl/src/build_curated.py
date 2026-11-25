"""Build the curated layer (analysis-ready tables) from the processed layer.

Input : data/processed/*   (Parquet written by the etl_*.py scripts)
Output: data/curated/<table>/part-0.parquet

Tables
  fact_ed_visits                NHAMCS + MIMIC visits in one common schema
  fact_opd_stage_intervals      OPD recorded stage intervals (eligible rows only)
  fact_lab_activity_intervals   PCR lab workflow intervals
  kpi_ed_by_year / kpi_ed_by_triage / kpi_ed_by_arrival_hour   (NHAMCS waits)
  kpi_early_departure_by_source
  kpi_opd_stage_intervals / kpi_opd_lab_tests / kpi_opd_stage_by_hour / kpi_opd_coverage
  kpi_lab_activity / kpi_lab_wait_by_hour
  dim_source / question_coverage

Sources are never joined on patients: they are different populations.
Every metric keeps its meaning (see dim_source and the *_semantics columns).
"""
import numpy as np
import pandas as pd

from common import CURATED_DIR, PROCESSED_DIR, write_parquet

EARLY_DEPARTURE_TYPES = ["left_without_being_seen", "left_before_treatment_complete",
                         "left_against_medical_advice", "eloped", "multiple_flags"]


def p90(s):
    return s.quantile(0.90)


def p95(s):
    return s.quantile(0.95)


def summary(group, col):
    """n / median / mean / p90 / p95 / max of one numeric column."""
    return group.agg(
        n=(col, "count"), median_minutes=(col, "median"), mean_minutes=(col, "mean"),
        p90_minutes=(col, p90), p95_minutes=(col, p95), max_minutes=(col, "max"),
    ).reset_index()


# ----------------------------------------------------------------- facts
def build_fact_ed_visits(nhamcs, mimic):
    n = pd.DataFrame({
        "source_system": "nhamcs",
        "case_key": nhamcs["case_key"],
        "survey_year": nhamcs["survey_year"].astype("Int16"),
        "wait_minutes_to_provider": nhamcs["wait_minutes_eligible"].astype("Float64"),
        "wait_status": nhamcs["wait_status"],
        "total_visit_minutes": nhamcs["length_of_visit_min"].astype("Float64"),
        "early_departure": nhamcs["any_early_departure"],
        "departure_type": np.select(
            [nhamcs["nodisp"].eq(1), nhamcs["departure_flag_overlap"],
             nhamcs["lwbs"].eq(1), nhamcs["lbtc"].eq(1), nhamcs["leftama"].eq(1)],
            ["unknown_disposition", "multiple_flags", "left_without_being_seen",
             "left_before_treatment_complete", "left_against_medical_advice"],
            default="none"),
        "age": nhamcs["age"].astype("Int16"),
        "triage_level": nhamcs["triage_level"],
        "triage_group": np.where(nhamcs["triage_level"].notna(),
                                 "level_" + nhamcs["triage_level"].astype("string"),
                                 nhamcs["triage_status"]),
        "arrival_hour": nhamcs["arrival_hour"],
        "patient_weight": nhamcs["patient_weight"].astype("Float64"),
        "wait_semantics": "first_physician_apn_pa_contact",
    })
    m = pd.DataFrame({
        "source_system": "mimic_demo",
        "case_key": mimic["case_key"],
        "survey_year": pd.Series(pd.NA, index=mimic.index, dtype="Int16"),
        "wait_minutes_to_provider": pd.Series(pd.NA, index=mimic.index, dtype="Float64"),
        "wait_status": "not_available",
        "total_visit_minutes": mimic["ed_stay_minutes"].astype("Float64"),
        "early_departure": mimic["early_departure"],
        "departure_type": np.where(mimic["early_departure"], mimic["disposition_code"], "none"),
        "age": pd.Series(pd.NA, index=mimic.index, dtype="Int16"),
        "triage_level": pd.Series(pd.NA, index=mimic.index, dtype="Int8"),
        "triage_group": "not_available",
        "arrival_hour": pd.Series(pd.NA, index=mimic.index, dtype="Int8"),
        "patient_weight": pd.Series(pd.NA, index=mimic.index, dtype="Float64"),
        "wait_semantics": "not_available_total_stay_only",
    })
    return pd.concat([n, m], ignore_index=True)


def build_fact_opd_stage_intervals(opd_events):
    keep = opd_events["eligible_interval_summary"] & (opd_events["activity"] != "appointment")
    cols = ["case_key", "patient_key", "activity", "source_label", "start_time", "start_date",
            "start_hour", "elapsed_minutes", "resource_key"]
    out = opd_events.loc[keep, cols].rename(columns={"activity": "stage", "source_label": "test_name"})
    out["metric_semantics"] = "recorded_interval_not_verified_queue_wait"
    return out.reset_index(drop=True)


def build_fact_lab_activity_intervals(intervals):
    cols = ["process_key", "process_kind", "activity", "is_wait_activity", "start_time",
            "start_date", "start_hour", "elapsed_minutes"]
    return intervals[cols].reset_index(drop=True)


# ------------------------------------------------------------------- KPIs
def build_kpi_ed_by_year(fact):
    n = fact[fact["source_system"] == "nhamcs"]
    g = n.groupby("survey_year")
    out = g.agg(
        visits=("case_key", "count"),
        visits_with_valid_wait=("wait_minutes_to_provider", "count"),
        median_wait_minutes=("wait_minutes_to_provider", "median"),
        p90_wait_minutes=("wait_minutes_to_provider", p90),
        p95_wait_minutes=("wait_minutes_to_provider", p95),
        early_departures=("early_departure", "sum"),
    ).reset_index()
    out["early_departure_pct"] = 100 * out["early_departures"] / out["visits"]
    out["note"] = "unweighted sample description, not national rates"
    return out


def build_kpi_ed_by_triage(fact):
    n = fact[fact["source_system"] == "nhamcs"]
    out = n.groupby("triage_group").agg(
        visits=("case_key", "count"),
        visits_with_valid_wait=("wait_minutes_to_provider", "count"),
        median_wait_minutes=("wait_minutes_to_provider", "median"),
        p90_wait_minutes=("wait_minutes_to_provider", p90),
        early_departures=("early_departure", "sum"),
    ).reset_index()
    out["early_departure_pct"] = 100 * out["early_departures"] / out["visits"]
    return out


def build_kpi_ed_by_arrival_hour(fact):
    n = fact[(fact["source_system"] == "nhamcs") & fact["arrival_hour"].notna()]
    out = n.groupby("arrival_hour").agg(
        visits=("case_key", "count"),
        visits_with_valid_wait=("wait_minutes_to_provider", "count"),
        median_wait_minutes=("wait_minutes_to_provider", "median"),
        p90_wait_minutes=("wait_minutes_to_provider", p90),
        early_departures=("early_departure", "sum"),
    ).reset_index()
    out["early_departure_pct"] = 100 * out["early_departures"] / out["visits"]
    return out


def build_kpi_early_departure_by_source(fact):
    out = fact.groupby(["source_system", "departure_type"]).size().rename("visits").reset_index()
    out["pct_of_source_visits"] = 100 * out["visits"] / out.groupby("source_system")["visits"].transform("sum")
    out["note"] = "categories from different sources are not comparable populations"
    return out


def build_kpi_opd_stage_intervals(stage):
    return summary(stage.groupby("stage"), "elapsed_minutes")


def build_kpi_opd_lab_tests(stage, top=25):
    lab = stage[(stage["stage"] == "lab") & stage["test_name"].notna()]
    out = summary(lab.groupby("test_name"), "elapsed_minutes")
    return out.sort_values("n", ascending=False).head(top).reset_index(drop=True)


def build_kpi_opd_stage_by_hour(stage):
    s = stage[stage["start_hour"].notna()]
    return summary(s.groupby(["stage", "start_hour"]), "elapsed_minutes")


def build_kpi_opd_coverage(lineage, visits):
    n = len(visits)
    out = (lineage.groupby("source_activity")["case_key"].nunique()
           .rename("appointments_with_stage_recorded").reset_index()
           .rename(columns={"source_activity": "stage"}))
    out["all_appointments"] = n
    out["recorded_pct"] = 100 * out["appointments_with_stage_recorded"] / n
    out["note"] = "recorded coverage, not a treatment-completion funnel"
    return out


def build_kpi_lab_activity(lab):
    return summary(lab.groupby(["process_kind", "activity", "is_wait_activity"]), "elapsed_minutes")


def build_kpi_lab_wait_by_hour(lab):
    w = lab[lab["activity"] == "Wait for plate validation"]
    out = summary(w.groupby("start_hour"), "elapsed_minutes")
    out["hour_basis"] = "UTC"
    return out


# --------------------------------------------------------- documentation
def build_dim_source():
    return pd.DataFrame([
        ["nhamcs", "CDC NHAMCS ED 2019-2022", "observed sampled ED visits", "ED visit",
         "2019-2022", "Q1, Q4", "Wait is first physician/APRN/PA contact, not doctor-only. "
         "Sample of many hospitals; unweighted counts are not national rates."],
        ["mimic_demo", "MIMIC-IV-ED Demo v2.2", "real de-identified demo subset", "ED visit",
         "dates shifted (de-identified)", "Q4", "222 visits only. Total ED stay is not waiting time."],
        ["opd", "HospitalOPD v1", "publisher-reported anonymized observational", "appointment / stage",
         "2024-2026 (local time, timezone unspecified)", "Q2 (stages), Q3",
         "Stage intervals are recorded intervals, not verified queue waits. "
         "Missing optional services are not drop-out."],
        ["pcr", "PCR Lab Data", "publisher-reported anonymized observational", "lab workflow event",
         "2023-04-02 to 2023-06-14 (UTC)", "Q3",
         "Workflow elapsed time, not staff busy time. Abandoned = engine state, not patient drop-out."],
    ], columns=["source_system", "name", "nature", "row_unit", "time_coverage",
                "answers_questions", "limitations"])


def build_question_coverage():
    return pd.DataFrame([
        ["1. Wait before seeing a doctor", "PARTIAL", "nhamcs",
         "kpi_ed_by_year, kpi_ed_by_triage, kpi_ed_by_arrival_hour",
         "First physician/APRN/PA contact; no verified doctor-only timestamp."],
        ["2. Department with longest queue wait", "NOT ESTABLISHED", "opd",
         "kpi_opd_stage_intervals (stages only)",
         "No comparable queue measurements across departments of one hospital."],
        ["3. Laboratory bottleneck", "PARTIAL", "pcr, opd",
         "kpi_lab_activity, kpi_lab_wait_by_hour, kpi_opd_lab_tests",
         "Delays are observed; their cause (staff/equipment) is not."],
        ["4. Patients not completing treatment", "SUPPORTED WITH LIMITED SCOPE", "nhamcs, mimic_demo",
         "kpi_early_departure_by_source", "ED early departures only; not a full treatment funnel."],
        ["5. Enough staff/equipment", "NOT ESTABLISHED", "-",
         "(needs simulation inputs)", "No rosters/capacity and no agreed service target."],
        ["6. Adding staff/equipment", "NOT ESTABLISHED", "-",
         "(needs simulation inputs)", "No observed intervention; only a labelled what-if model is possible."],
    ], columns=["question", "status", "sources", "curated_tables", "evidence_limit"])


# ------------------------------------------------------------------- main
def build_all(nhamcs, mimic, opd_events, opd_visits, opd_lineage, lab_intervals):
    fact_ed = build_fact_ed_visits(nhamcs, mimic)
    fact_opd = build_fact_opd_stage_intervals(opd_events)
    fact_lab = build_fact_lab_activity_intervals(lab_intervals)
    return {
        "fact_ed_visits": fact_ed,
        "fact_opd_stage_intervals": fact_opd,
        "fact_lab_activity_intervals": fact_lab,
        "kpi_ed_by_year": build_kpi_ed_by_year(fact_ed),
        "kpi_ed_by_triage": build_kpi_ed_by_triage(fact_ed),
        "kpi_ed_by_arrival_hour": build_kpi_ed_by_arrival_hour(fact_ed),
        "kpi_early_departure_by_source": build_kpi_early_departure_by_source(fact_ed),
        "kpi_opd_stage_intervals": build_kpi_opd_stage_intervals(fact_opd),
        "kpi_opd_lab_tests": build_kpi_opd_lab_tests(fact_opd),
        "kpi_opd_stage_by_hour": build_kpi_opd_stage_by_hour(fact_opd),
        "kpi_opd_coverage": build_kpi_opd_coverage(opd_lineage, opd_visits),
        "kpi_lab_activity": build_kpi_lab_activity(fact_lab),
        "kpi_lab_wait_by_hour": build_kpi_lab_wait_by_hour(fact_lab),
        "dim_source": build_dim_source(),
        "question_coverage": build_question_coverage(),
    }


def read_processed(name):
    """Read a processed table. Partition columns come back as categories:
    callers cast them to plain types."""
    return pd.read_parquet(PROCESSED_DIR / name)


def main():
    nhamcs = read_processed("nhamcs")
    nhamcs["survey_year"] = nhamcs["survey_year"].astype("int16")
    mimic = read_processed("mimic")
    opd_events = read_processed("opd_events")
    opd_events["activity"] = opd_events["activity"].astype(str)
    opd_visits = read_processed("opd_visits")
    opd_lineage = read_processed("opd_event_lineage")
    lab = read_processed("pcr_activity_intervals")
    lab["process_kind"] = lab["process_kind"].astype(str)

    tables = build_all(nhamcs, mimic, opd_events, opd_visits, opd_lineage, lab)
    for name, df in tables.items():
        write_parquet(df, CURATED_DIR, name)
    print(f"[curated] wrote {len(tables)} tables")


if __name__ == "__main__":
    main()
