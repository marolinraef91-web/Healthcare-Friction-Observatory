"""Offline check of Healthcare_KPIs.sql against the notebook results.

What it does
  * loads data/ed.csv, opd.csv, lab.csv into an in-memory SQLite database
  * runs the 7 queries of Healthcare_KPIs.sql after translating the few Snowflake-only constructs
  * compares every returned number with the matching results/*.csv written by the notebook

What it proves and what it does NOT
  * It proves that the filters, groupings and metric definitions written in the SQL give the same numbers as
    the notebook on the exported data.
  * It does NOT run on Snowflake. Syntax and behaviour that are specific to Snowflake are only translated here.
    The final check is still to run Healthcare_KPIs.sql in Snowflake and compare.

Translated: HEALTHCARE_FRICTION_DB.DW. prefix, 'inf'::FLOAT, IFF, TO_VARCHAR, MEDIAN, PERCENTILE_CONT ... WITHIN GROUP.
MEDIAN and PERCENTILE_CONT use linear interpolation between the two nearest ranks, ignoring NULLs (Snowflake documentation).
"""
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(".")
SQL = (ROOT / "Healthcare_KPIs.sql").read_text(encoding="utf-8")
TOL = 0.0051          # results CSVs are rounded to 2 decimals: allow half a unit of the last digit


# ---------------------------------------------------------------- Snowflake-equivalent aggregates
class _Collect:
    def __init__(self):
        self.v = []

    def step(self, x):
        if x is not None:
            self.v.append(float(x))


def _pct(values, p):
    if not values:
        return None
    s = sorted(values)
    pos = (len(s) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


class Median(_Collect):
    def finalize(self):
        return _pct(self.v, 0.5)


class PctCont:
    def __init__(self):
        self.v, self.p = [], None

    def step(self, x, p):
        self.p = float(p)
        if x is not None:
            self.v.append(float(x))

    def finalize(self):
        return _pct(self.v, self.p)


def _to_varchar(x):
    if x is None:
        return None
    if x in (0, 1) and isinstance(x, int):
        return "true" if x else "false"
    return str(x)


def translate(q):
    q = q.replace("HEALTHCARE_FRICTION_DB.DW.", "")
    q = q.replace("'inf'::FLOAT", "9e999")
    q = re.sub(r"\bIFF\(", "IIF(", q)
    q = re.sub(r"PERCENTILE_CONT\(([0-9.]+)\)\s+WITHIN GROUP \(ORDER BY (\w+)\)", r"PCT_CONT(\2, \1)", q)
    return q


# ---------------------------------------------------------------- load exports
def load(name, bool_cols=()):
    df = pd.read_csv(ROOT / "data" / name, low_memory=False)
    df.columns = [c.upper() for c in df.columns]
    for c in bool_cols:
        df[c] = df[c].map(lambda v: None if pd.isna(v) else int(str(v).strip().lower() == "true"))
    return df


con = sqlite3.connect(":memory:")
con.create_aggregate("MEDIAN", 1, Median)
con.create_aggregate("PCT_CONT", 2, PctCont)
con.create_function("TO_VARCHAR", 1, _to_varchar)
load("ed.csv", ["EARLY_DEPARTURE"]).to_sql("FACT_ED_VISITS", con, index=False)
load("opd.csv").to_sql("FACT_OPD_STAGE_INTERVALS", con, index=False)
load("lab.csv", ["IS_WAIT_ACTIVITY"]).to_sql("FACT_LAB_ACTIVITY_INTERVALS", con, index=False)

# ---------------------------------------------------------------- the 7 queries and their notebook files
statements = [s.strip() for s in SQL.split(";\n") if re.search(r"\bSELECT\b", s)]
assert len(statements) == 7, f"expected 7 queries, found {len(statements)}"
ED = {"VISITS": "visits", "EARLY_DEPARTURES": "early_departures", "EARLY_DEPARTURE_PCT": "early_departure_pct",
      "WAIT_N_VALID": "wait_n_valid", "WAIT_MEAN": "wait_mean", "WAIT_MEDIAN": "wait_median",
      "WAIT_P90": "wait_p90", "WAIT_P95": "wait_p95", "LOS_MEAN": "los_mean", "LOS_MEDIAN": "los_median"}
STAT = {"INTERVALS": "intervals", "MEAN": "mean", "MEDIAN": "median", "P90": "p90", "P95": "p95"}
PLAN = [
    ("1 ED by source", "ed_by_source.csv", ["SOURCE_SYSTEM"], ED),
    ("2 ED by year", "ed_by_year.csv", ["SURVEY_YEAR"], ED),
    ("3 ED by triage group", "ed_by_triage_group.csv", ["TRIAGE_GROUP"], ED),
    ("4 ED by arrival hour", "ed_by_arrival_hour.csv", ["ARRIVAL_HOUR"], ED),
    ("5 OPD by stage", "opd_stage_summary.csv", ["STAGE"], STAT),
    ("6 LAB by activity", "lab_activity_summary.csv", ["ACTIVITY", "IS_EXPLICIT_WAIT_ACTIVITY"], STAT),
    ("7 LAB waits by hour", "lab_explicit_wait_by_hour.csv", ["START_HOUR"], STAT),
]
CSV_KEY = {"SOURCE_SYSTEM": "SOURCE_SYSTEM", "SURVEY_YEAR": "SURVEY_YEAR", "TRIAGE_GROUP": "TRIAGE_GROUP",
           "ARRIVAL_HOUR": "ARRIVAL_HOUR", "STAGE": "STAGE", "ACTIVITY": "ACTIVITY",
           "IS_EXPLICIT_WAIT_ACTIVITY": "is_explicit_wait_activity", "START_HOUR": "START_HOUR"}


def norm_key(v):
    if isinstance(v, (bool,)) or str(v) in ("True", "False", "true", "false"):
        return str(v).lower() == "true"
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return str(v)


rows, bad = [], 0
for (label, csv_name, keys, cols), stmt in zip(PLAN, statements):
    sql_df = pd.read_sql_query(translate(stmt), con)
    sql_df.columns = [c.upper() for c in sql_df.columns]
    nb_df = pd.read_csv(ROOT / "results" / csv_name)
    sql_map = {tuple(norm_key(r[k]) for k in keys): r for _, r in sql_df.iterrows()}
    nb_map = {tuple(norm_key(r[CSV_KEY[k]]) for k in keys): r for _, r in nb_df.iterrows()}
    only_sql, only_nb = set(sql_map) - set(nb_map), set(nb_map) - set(sql_map)
    compared = mismatches = 0
    worst = 0.0
    for k in set(sql_map) & set(nb_map):
        for scol, ncol in cols.items():
            a, b = sql_map[k][scol], nb_map[k][ncol]
            a_nan, b_nan = pd.isna(a), pd.isna(b)
            compared += 1
            if a_nan and b_nan:
                continue
            d = float("inf") if a_nan != b_nan else abs(float(a) - float(b))
            worst = max(worst, d if d != float("inf") else 1e9)
            if d > TOL:
                mismatches += 1
                print(f"  MISMATCH {label} {k} {scol}: sql={a} notebook={b}")
    ok = not mismatches and not only_sql and not only_nb
    bad += (not ok)
    rows.append({"query": label, "result_file": csv_name, "groups_sql": len(sql_map), "groups_notebook": len(nb_map),
                 "groups_only_in_sql": len(only_sql), "groups_only_in_notebook": len(only_nb),
                 "values_compared": compared, "values_different": mismatches,
                 "largest_difference": round(worst, 6) if worst < 1e8 else "NaN-vs-number",
                 "status": "MATCH" if ok else "DIFFERENT"})

report = pd.DataFrame(rows)
print(report.to_string(index=False))
out = ROOT / "results" / "sql_parity_report.csv"
report.to_csv(out, index=False)
print(f"\nwritten: {out}")
print("ALL 7 QUERIES MATCH THE NOTEBOOK (offline, SQLite translation, not run on Snowflake)" if not bad
      else f"{bad} query(ies) differ: see messages above")
sys.exit(1 if bad else 0)
