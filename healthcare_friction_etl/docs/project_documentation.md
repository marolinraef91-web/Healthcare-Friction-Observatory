# Healthcare Friction Observatory: Project Documentation

Covers: task assignment, problem statement, requirements, risk assessment and the
user manual for the data pipeline. Status as of 2 December 2026.

---

## 1. Task Assignment & Roles

| # | Role | Responsibility | Deliverables | Tools | Status |
|---|---|---|---|---|---|
| 1 | Data Collection & Exploration | Find, download and understand the data sources; profile them | Exploration notebooks, Data Dictionary, Data Quality Report | Python, Pandas, NumPy, Google Colab | Done |
| 2 | Data Engineering & ETL | Build the pipeline: clean, transform, Raw / Processed / Curated layers, cloud upload, data catalog, pipeline documentation | ETL code, layer structure, cloud storage, data catalog, tests | Python, Pandas, PyArrow, Pytest, Azure Storage | Done |
| 3 | Database & Snowflake | ERD, fact and dimension tables, Snowflake database and schemas, load data, validation queries | ERD, SQL scripts, Snowflake warehouse | Snowflake, SQL | Delivered; open points in `bug_report.md` (issues 17 and 18) |
| 4 | Data Analytics & KPIs | Waiting times, patient journey, bottlenecks, length of stay, results and recommendations | Analysis notebook, SQL queries, KPI results | Python, Pandas, SQL, Matplotlib | Fixed version prepared; Snowflake cross-check pending, see `bug_report.md` (issue 18) |
| 5 | Simulation & What-if | Queue simulation, effect of more staff, appointment redistribution, scenario comparison | Simulation code, scenario comparison, results | Python, SimPy, Pandas, Matplotlib | Delivered; synthetic assumptions, see `bug_report.md` (issue 19) |
| 6 | Power BI Dashboard & Integration | Dashboard, KPIs and charts, simulation results, integration testing | Dashboard, integration, screenshots | Power BI, Power Query, DAX | Not started |

Dependencies: 1 feeds 2; 2 feeds 3, 4, 5; 3 and 4 feed 6; 5 feeds 6. Persons 4, 5
and 6 can start from `data/curated` in the repository without waiting for 3.

Version control: one feature branch per person (`feature/<name>`), merged into
`main` through pull requests.

---

## 2. Problem Statement & Objectives

### Problem

Hospitals lose time and capacity to waiting, but the evidence sits in separate
sources with different formats, populations and meanings: national emergency
department survey data, a small de-identified ED sample, outpatient stage logs and
laboratory workflow logs. Used as they are, the numbers are easy to misread (for
example a length of stay read as a waiting time) and cannot be compared safely.

### Scope

Operational efficiency and the patient journey. The project does **not** diagnose
diseases or evaluate treatment.

### Objectives

1. Collect four real data sources and document their quality and limits.
2. Build a repeatable pipeline that turns them into clean, typed, analysis-ready tables
   without silently dropping or guessing data.
3. Store the result in cloud storage and load it into a data warehouse.
4. Measure waiting time, bottlenecks and early departures from the data.
5. Test improvement scenarios (more staff, different appointment spread) with a
   clearly labelled simulation.
6. Present the results in an interactive dashboard.

### Questions the project supports

| # | Question | What the data can say |
|---|---|---|
| 1 | Wait before seeing a doctor | Partial: first provider contact only |
| 2 | Department with the longest wait | Not established (outpatient stages only) |
| 3 | Laboratory bottleneck | Partial: delays are observed, causes are not |
| 4 | Patients not completing treatment | Supported for ED early departures only |
| 5 | Enough staff or equipment | Not established: no rosters or capacity data |
| 6 | Effect of adding staff or equipment | Not established; only a labelled simulation is possible |

---

## 3. Requirements

### 3.1 Stakeholders

| Stakeholder | Need |
|---|---|
| Hospital management (end beneficiary) | Know where patients wait and what to change |
| Data analyst (Person 4) | Clean tables with documented meaning, reliable KPIs |
| Simulation developer (Person 5) | Distributions of waiting and service times to calibrate a model |
| BI developer (Person 6) | Stable, well-named tables to connect Power BI to |
| Database engineer (Person 3) | Typed Parquet files and a catalog to design the schema from |
| Instructor / reviewer | Documented, reproducible, tested work delivered on GitHub |

### 3.2 User stories

- As a data analyst, I want waiting times with a status column, so that I never
  average values that were really "unknown".
- As a data analyst, I want each metric's meaning written down, so that I do not
  present a length of stay as a waiting time.
- As a database engineer, I want a catalog of every table, column and type, so that
  I can design the warehouse without opening each file.
- As a simulation developer, I want interval tables for the outpatient stages and
  the lab, so that I can fit realistic service times.
- As a BI developer, I want a small set of curated KPI and fact tables, so that the
  dashboard needs little transformation.
- As a team member, I want the whole pipeline to run with one command, so that I can
  reproduce the data on my own machine.
- As a reviewer, I want automated tests and a clear README, so that I can verify the
  work quickly.

### 3.3 Functional requirements

| ID | Requirement |
|---|---|
| FR1 | Ingest the four sources from `data/raw` (8 tables) |
| FR2 | Convert sentinel codes (-9, -8, -7) to null and keep a status column |
| FR3 | Flag questionable rows instead of dropping them |
| FR4 | Write typed Parquet to `data/processed`, partitioned where useful |
| FR5 | Build 15 curated tables (facts, KPIs, `dim_source`, `question_coverage`) |
| FR6 | Stop with an error if a quality check fails, before writing output |
| FR7 | Generate a data catalog (tables, columns, types, row counts, partitions) |
| FR8 | Upload the three layers to cloud storage without duplicates on re-run |
| FR9 | Run the whole pipeline with one command |
| FR10 | Provide automated tests for cleaning, curated tables, catalog and upload logic |

### 3.4 Non-functional requirements

| Area | Requirement | Evidence |
|---|---|---|
| Integrity | No row is lost in cleaning | Raw and Processed both hold 763,934 rows |
| Reproducibility | Re-running gives the same output with no duplicates | Target folder is wiped before writing |
| Performance | Full pipeline on a laptop in seconds | About 6 seconds |
| Quality | Tests pass before delivery | 34 tests pass |
| Security | No key or password in the repository | `.gitignore`, environment variable, storage integration, SAS tokens |
| Portability | Runs on Windows with Python 3.13 | `requirements.txt` |
| Maintainability | One script per source, shared helpers, documented rules | `src/`, `README.md` |
| Privacy | No cross-source patient linkage; sources are de-identified | README rule |

---

## 4. Risk Assessment & Mitigation

| # | Risk | Likelihood | Impact | Mitigation | Outcome |
|---|---|---|---|---|---|
| R1 | Misreading metrics (length of stay as wait, abandoned process as patient drop-out) | High | High | Metric meanings written in the README and `question_coverage` | Mitigated |
| R2 | Poor data quality (sentinel codes, mixed date formats, unreadable end times) | High | Medium | Null plus status, flags, never guess, tests | Mitigated |
| R3 | Joining unrelated sources by patient gives false results | Medium | High | Sources kept separate by design | Mitigated |
| R4 | Cloud restrictions on the student subscription | High | Medium | Allowed region for storage; Python data catalog replaces Synapse | Occurred, workaround in place |
| R5 | Credential leak (storage key shared in chat) | Medium | High | Rotate or delete the old account, environment variable only, storage integration or SAS token for sharing | Occurred, handled |
| R6 | Deadline pressure; Persons 4, 5, 6 start late | High | High | Curated tables on GitHub so they can start now; clear task split | Occurred; Persons 3 to 5 delivered, Person 6 pending |
| R7 | Private repository blocks tools that download by URL | Medium | Medium | Add collaborators, token, or upload from a local clone | Open |
| R8 | Large generated data bloats the repository | Low | Medium | Only `raw` and `curated` committed (about 24 MB); `processed` regenerated | Mitigated |
| R9 | Data cannot answer questions 2, 5, 6 | High | Medium | State it plainly; simulation clearly labelled as assumptions | Accepted |
| R10 | Merge conflicts between branches | Medium | Low | Small pull requests, merge in order, resolve in README | Mitigated |

---

## 5. User Manual: Running the Data Pipeline

### 5.1 What you need

- Windows, Python 3.13, Git (or GitHub Desktop)
- About 100 MB of free disk space
- The repository (`git clone` or GitHub Desktop)

### 5.2 First-time setup

Open PowerShell in the `healthcare_friction_etl` folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

If scripts are blocked by the execution policy, do not activate the environment;
call `.venv\Scripts\python` directly as in the commands below.

### 5.3 Check the input

`data\raw` must contain 8 files: `nhamcs_visits.csv.gz`, `mimic_demo_visits.csv.gz`,
`opd_events.csv.gz`, `opd_visits.csv.gz`, `opd_event_lineage.csv.gz`,
`pcr_processes.csv.gz`, `pcr_events.csv.gz`, `pcr_activity_intervals.csv.gz`.

### 5.4 Run

```
.venv\Scripts\python -m pytest                   # 34 passed
.venv\Scripts\python src\run_pipeline.py         # raw -> processed -> curated
.venv\Scripts\python src\build_catalog.py        # writes docs\data_catalog.md
```

Output:

| Folder | Content |
|---|---|
| `data\processed` | Cleaned Parquet, one folder per table |
| `data\curated` | 15 analysis-ready tables, `<table>\part-0.parquet` |
| `docs\data_catalog.md` | Every table, column, type and row count |

### 5.5 Read the data

```python
import pandas as pd
df = pd.read_parquet("data/curated/fact_ed_visits")
df.head()
```

Read `README.md` (metric meanings) before using any number.

### 5.6 Upload to Azure (optional)

1. Create a Storage account with hierarchical namespace and a container
   `healthcare-friction`.
2. In the same PowerShell window set the connection string (never share it):
   ```
   $env:AZURE_STORAGE_CONNECTION_STRING = "<connection string>"
   ```
3. Check, then upload:
   ```
   .venv\Scripts\python src\upload_azure.py --container healthcare-friction --dry-run
   .venv\Scripts\python src\upload_azure.py --container healthcare-friction
   ```
   Expected: 40 files uploaded. The variable disappears when the window closes.

### 5.7 Troubleshooting

| Message or symptom | Meaning and fix |
|---|---|
| `Activate.ps1` blocked | Use `.venv\Scripts\python` directly |
| Script stops with a check error | A quality check failed; read the message, nothing was written |
| `no files` on upload | `data\raw` (or processed / curated) is empty; copy the files or run the pipeline |
| Connection string missing details | You pasted the key; use the Connection string from Access keys |
| env var not set | Set it again in the current PowerShell window |
| `RequestDisallowedByAzure` | The subscription allows only some regions; choose an allowed one |

More issues and their fixes: `docs/bug_report.md`.
