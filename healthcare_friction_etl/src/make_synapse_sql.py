"""Generate the Azure Synapse serverless SQL that acts as the Data Catalog.

    python src/make_synapse_sql.py --account <storage_account_name>

Writes docs/synapse_catalog.sql. Run its PART 1 on the "master" database and
PART 2 on the new "healthcare_friction" database (Synapse Studio -> Develop ->
SQL script). Every processed and curated table becomes a view over the Parquet
files in the storage account (the schema is read from the files), which plays
the role of AWS Glue Crawler + Data Catalog, and the views are queried like
Athena tables.
"""
import argparse
import re

from common import ROOT

DATABASE = "healthcare_friction"
DEFAULT_CONTAINER = "healthcare-friction"

# (layer, table, partition column, SQL type)  - partition = folder "<col>=<value>"
TABLES = [
    ("processed", "nhamcs", ("survey_year", "INT")),
    ("processed", "mimic", None),
    ("processed", "opd_events", ("activity", "VARCHAR(30)")),
    ("processed", "opd_visits", None),
    ("processed", "opd_event_lineage", None),
    ("processed", "pcr_processes", None),
    ("processed", "pcr_events", None),
    ("processed", "pcr_activity_intervals", ("process_kind", "VARCHAR(20)")),
] + [("curated", name, None) for name in [
    "fact_ed_visits", "fact_opd_stage_intervals", "fact_lab_activity_intervals",
    "kpi_ed_by_year", "kpi_ed_by_triage", "kpi_ed_by_arrival_hour",
    "kpi_early_departure_by_source", "kpi_opd_stage_intervals", "kpi_opd_lab_tests",
    "kpi_opd_stage_by_hour", "kpi_opd_coverage", "kpi_lab_activity",
    "kpi_lab_wait_by_hour", "dim_source", "question_coverage"]]

SAMPLE_QUERIES = """\
-- PART 3: sample queries (run them one at a time; good for screenshots)
SELECT * FROM curated.question_coverage;
SELECT * FROM curated.kpi_ed_by_year ORDER BY survey_year;
SELECT TOP 10 * FROM curated.kpi_lab_activity ORDER BY p95_minutes DESC;
SELECT stage, n, median_minutes, p95_minutes FROM curated.kpi_opd_stage_intervals;
SELECT survey_year, COUNT(*) AS visits FROM processed.nhamcs GROUP BY survey_year ORDER BY survey_year;
"""


def view_sql(layer, table, partition):
    """One CREATE OR ALTER VIEW statement, wrapped in EXEC (Synapse Studio runs
    a script as a single batch, and CREATE VIEW must be alone in its batch)."""
    if partition:
        col, sql_type = partition
        path = f"{layer}/{table}/{col}=*/*.parquet"
        select = f"r.*, CAST(r.filepath(1) AS {sql_type}) AS {col}"
    else:
        path = f"{layer}/{table}/*.parquet"
        select = "r.*"
    inner = (f"CREATE OR ALTER VIEW {layer}.{table} AS SELECT {select} FROM OPENROWSET("
             f"BULK '{path}', DATA_SOURCE = 'hf_lake', FORMAT = 'PARQUET') AS r")
    return "EXEC('" + inner.replace("'", "''") + "');"


def build_sql(account, container=DEFAULT_CONTAINER):
    if not re.fullmatch(r"[a-z0-9]{3,24}", account):
        raise ValueError("storage account names are 3-24 lowercase letters/digits")
    lines = [
        "-- PART 1: run while connected to the built-in 'master' database",
        f"CREATE DATABASE {DATABASE} COLLATE Latin1_General_100_BIN2_UTF8;",
        "",
        f"-- PART 2: switch the database selector to '{DATABASE}', then run all of this",
        "IF SCHEMA_ID('processed') IS NULL EXEC('CREATE SCHEMA processed');",
        "IF SCHEMA_ID('curated') IS NULL EXEC('CREATE SCHEMA curated');",
        "IF NOT EXISTS (SELECT 1 FROM sys.external_data_sources WHERE name = 'hf_lake')",
        f"    CREATE EXTERNAL DATA SOURCE hf_lake WITH (LOCATION = "
        f"'https://{account}.dfs.core.windows.net/{container}');",
        "",
    ]
    lines += [view_sql(*t) for t in TABLES]
    lines += ["", SAMPLE_QUERIES]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--account", required=True, help="storage account name")
    parser.add_argument("--container", default=DEFAULT_CONTAINER)
    args = parser.parse_args(argv)
    out = ROOT / "docs" / "synapse_catalog.sql"
    out.parent.mkdir(exist_ok=True)
    out.write_text(build_sql(args.account, args.container), encoding="utf-8")
    print(f"wrote {out} ({len(TABLES)} views)")


if __name__ == "__main__":
    main()
