# Healthcare Friction ETL

Data-engineering pipeline for the *Healthcare Friction Observatory* project: it
moves four real hospital data sources through **raw → processed → curated**
layers, validates every step, and publishes the result to cloud storage with a
queryable catalog.

The project analyses **operational efficiency and the patient journey**, not
diagnosis. The questions it supports: wait before seeing a doctor, longest
waits, laboratory bottlenecks, patients leaving before completing care, staffing
adequacy, and what-if resource changes.

## Architecture

```mermaid
flowchart LR
    A[Step 1 prepared tables<br/>data/raw] --> B[ETL scripts<br/>src/etl_*.py]
    B --> C[data/processed<br/>clean, typed Parquet]
    C --> D[build_curated.py]
    D --> E[data/curated<br/>facts + KPIs]
    A & C & E --> F[upload_azure.py]
    F --> G[(Azure Storage<br/>ADLS Gen2)]
    A & C & E --> H[build_catalog.py<br/>docs/data_catalog.md]
    G --> I[Snowflake DW and MART<br/>Person 3]
    I --> J[Analytics, simulation, dashboard<br/>Persons 4 to 6]
```

| Layer | Folder | Content |
|---|---|---|
| Raw (bronze) | `data/raw` | Step 1 output tables, exactly as received (never modified). Original source files stay in the Step 1 package. |
| Processed (silver) | `data/processed` | One Parquet table per source table: snake_case names, explicit types, sentinel codes turned into nulls, partitioned where useful. |
| Curated (gold) | `data/curated` | 15 analysis-ready tables: 3 facts, 10 KPI tables, `dim_source`, `question_coverage`. |

## Sources (kept separate on purpose)

| Source | Rows | What it is |
|---|---|---|
| CDC NHAMCS 2019-2022 | 66,573 | Sampled ED visits from many US hospitals |
| MIMIC-IV-ED demo v2.2 | 222 | De-identified ED visits (small demo subset) |
| HospitalOPD v1 | 49,912 appointments | Outpatient stages: prescription, lab, imaging, pharmacy |
| PCR Lab Data | 317,905 events | Laboratory workflow logs |

They are different populations. **No cross-source patient join is made.**

## Run

```
pip install -r requirements.txt
python -m pytest                    # 34 tests
python src/run_pipeline.py          # raw -> processed -> curated (about 6 s)
python src/build_catalog.py         # writes docs/data_catalog.md and .json
```

Individual steps: `src/etl_nhamcs.py`, `etl_mimic.py`, `etl_opd.py`,
`etl_pcr.py`, `build_curated.py`. Each ETL script reads from `data/raw`,
runs quality checks, and **stops with an error if a check fails** before
anything is written.

## Cleaning rules

- Negative codes (`-9` blank, `-8` unknown, `-7` not applicable) are not values:
  they become null, and a status column keeps the reason (`wait_status`,
  `triage_status`, `end_status`).
- Nothing is dropped. Questionable rows are flagged (`wait_exceeds_visit`,
  `negative_interval`, `ambiguous_visit_link`, ...).
- Unparseable OPD lab end times (4,643) are kept as `end_status = unparseable`
  with the original text in `end_raw`. They are never guessed.
- Writing a table first deletes its folder, so re-running never duplicates rows.
- Each script cross-checks its output against the Step 1 results (row counts,
  medians, early-departure counts).

## Metric meanings (read before using the numbers)

- NHAMCS wait = time to first physician / APRN / PA contact, not doctor-only.
  Counts are unweighted sample descriptions, not national rates.
- MIMIC `ed_stay_minutes` = total time in the ED, not waiting time. Its dates are
  shifted by de-identification.
- OPD `elapsed_minutes` = recorded stage interval, not a verified queue wait.
- PCR `elapsed_minutes` = workflow elapsed time, not staff busy time, and a delay
  does not prove its cause. `engine_abandoned` is a system state, not patient
  drop-out.

## Cloud storage (Azure)

AWS equivalent: Storage account (ADLS Gen2) = S3. The three layers are uploaded
as folders inside one container (`healthcare-friction`): `raw/` (bronze),
`processed/` (silver), `curated/` (gold).

1. Create a Storage account with **Hierarchical namespace** enabled (Primary
   service: *Azure Data Lake Storage Gen2*) and a container `healthcare-friction`.
2. Set the connection string in the current PowerShell window (Access keys page):
   `$env:AZURE_STORAGE_CONNECTION_STRING = "<connection string>"`.
   **It is a secret: never commit it or paste it in chat.**
3. `python src/upload_azure.py --container healthcare-friction --dry-run` lists
   the files, then run without `--dry-run`. 40 files (52.6 MB) are uploaded;
   re-running replaces the old copy first, so nothing is duplicated.

### Data catalog (Glue Crawler / Data Catalog equivalent)

`python src/build_catalog.py` scans all three layers and writes
`docs/data_catalog.md` and `docs/data_catalog.json` (tables, columns, types,
row counts, partitions). It runs locally and needs no cloud service.

### Synapse (not completed)

`src/make_synapse_sql.py` generates `docs/synapse_catalog.sql` (23 SQL views over
the Parquet files). Creating the Synapse workspace was **blocked by the Azure for
Students subscription**: Poland Central is not allowed by policy, Germany West
Central refuses new SQL servers, and Spain Central has Synapse disabled for the
subscription. The Python data catalog above covers the same need. The SQL file
is ready to run if a subscription that allows Synapse becomes available.

### Reading the data from GitHub

The `data/raw` and `data/curated` folders are committed to the repository so the
next person can load them. The repository is **private**, so a tool such as Azure
cannot download the files by URL without a token; either make the repository
public (only if the data may be shared), use a token, or upload with
`upload_azure.py` from a local clone. `data/processed` is not committed because
`run_pipeline.py` regenerates it in seconds.

## Loading into Snowflake (Person 3)

Snowflake reads the `curated/` folder of the Azure container through a *storage
integration* (Azure AD consent plus the role *Storage Blob Data Reader*), so no key
or token is stored in the SQL. The script `snowflake_load.sql` (in the Person 3
branch) creates the schemas `STAGING`, `DW` and `MART`, loads the 15 curated tables
with `COPY INTO ... MATCH_BY_COLUMN_NAME`, and builds `DIM_HOUR` and `DIM_DATE`
inside Snowflake (the Python ETL does not produce them). After a load, compare the
row counts with `docs/data_catalog.md`.

## Rest of the project

| Part | Where | Note |
|---|---|---|
| Person 3: ERD, Snowflake | `feature/person3-snowflake` | See `docs/bug_report.md`, issue 17 |
| Person 4: analytics, KPIs | `feature/person4-analytics` | See `docs/bug_report.md`, issue 18 |
| Person 5: simulation | `feature/person5-simulation` | Synthetic assumptions, issue 19 |
| Person 6: Power BI | not received yet | |

Project-level documents (roles, plan, UML, architecture, test plan, bug report) are
in `docs/`; start with `docs/project_documentation.md`.

## Which questions the data can answer

| Question | Status |
|---|---|
| 1. Wait before seeing a doctor | Partial (first provider contact only) |
| 2. Department with longest wait | Not established (OPD stages only) |
| 3. Laboratory bottleneck | Partial (delays observed, causes not) |
| 4. Patients not completing treatment | Supported, ED early departures only |
| 5. Enough staff / equipment | Not established (no rosters or capacity data) |
| 6. Effect of adding staff / equipment | Not established; only a labelled simulation is possible |

## Project layout

```
src/        common.py, etl_*.py, build_curated.py, run_pipeline.py,
            upload_azure.py, make_synapse_sql.py, build_catalog.py
tests/      unit tests plus real-data checks (skipped if data is absent)
data/       raw / curated (committed); processed (git-ignored)
docs/       data catalog, Synapse SQL, test plan, bug report, project documents and diagrams
notebooks/  exploration notebooks
```
