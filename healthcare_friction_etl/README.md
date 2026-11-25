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
    G --> H[Synapse serverless<br/>views = Data Catalog]
    H --> I[SQL queries / BI]
```

| Layer | Folder | Content |
|---|---|---|
| Raw | `data/raw` | Step 1 output tables, exactly as received (never modified). Original source files stay in the Step 1 package. |
| Processed | `data/processed` | One Parquet table per source table: snake_case names, explicit types, sentinel codes turned into nulls, partitioned where useful. |
| Curated | `data/curated` | 15 analysis-ready tables: 3 facts, 10 KPI tables, `dim_source`, `question_coverage`. |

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
python -m pytest                    # 32 tests
python src/run_pipeline.py          # raw -> processed -> curated (about 6 s)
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

## Cloud deployment (Azure)

AWS equivalents: Storage account (ADLS Gen2) = S3, Synapse serverless views =
Glue Data Catalog, Synapse SQL = Athena.

1. Create a Storage account with **Hierarchical namespace** enabled.
2. Set `AZURE_STORAGE_CONNECTION_STRING` (Access keys page of the account).
3. `python src/upload_azure.py` uploads `raw/`, `processed/`, `curated/`
   (`--dry-run` lists the files first).
4. Create a Synapse workspace on that account and make sure your user has the
   *Storage Blob Data Contributor* role on it.
5. `python src/make_synapse_sql.py --account <storage_account_name>` writes
   `docs/synapse_catalog.sql`. Run PART 1 on `master`, then PART 2 on the new
   `healthcare_friction` database. This creates 23 views (8 processed, 15 curated).
6. Query them, for example `SELECT * FROM curated.question_coverage;`.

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
            upload_azure.py, make_synapse_sql.py
tests/      unit tests plus real-data checks (skipped if data is absent)
data/       raw / processed / curated   (git-ignored)
docs/       generated SQL catalog
notebooks/  exploration notebooks
```
