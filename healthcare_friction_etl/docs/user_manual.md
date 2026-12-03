# User Manual: Healthcare Friction Observatory

How to use the project from the raw data to the dashboard. It is written for a
person who has not worked on the project before: a team member, a reviewer or an
instructor.

## 1. What the project does

The project studies **operational friction in healthcare**: how long patients wait,
where the process slows down, and what could change it. It does not diagnose
patients and does not give clinical advice.

| Question | What the project can say |
|---|---|
| 1. How long do patients wait before seeing a doctor? | Partly: ED time to first physician, APRN or PA contact (NHAMCS) |
| 2. Which department has the longest queue? | Not established: only OPD stages exist |
| 3. Where is the laboratory bottleneck? | Partly: delays are observed, causes are not |
| 4. How many patients leave before completing care? | Supported for ED early departures only |
| 5. Is there enough staff and equipment? | Not established: no rosters or capacity data |
| 6. What happens if staff or appointments change? | Only a labelled simulation, based on assumptions |

## 2. How the work is organised

Six parts, one owner each, connected in a line:

| Part | Owner | What it delivers |
|---|---|---|
| 1. Data collection and exploration | Person 1 | Source tables and the data dictionary |
| 2. Data engineering and ETL | Person 2 | Clean Parquet layers, cloud copy, data catalog |
| 3. Database and Snowflake | Person 3 | Warehouse tables, ERD, `snowflake_load.sql` |
| 4. Analytics and KPIs | Person 4 | Notebook, KPI tables, charts, findings |
| 5. Simulation and what-if | Person 5 | Queue simulation and scenario comparison |
| 6. Dashboard | Person 6 | Dashboard preview page and Power BI file |

Data flows in one direction: `data/raw` to `data/processed` to `data/curated`, then
to Azure Storage, then to Snowflake, then to the analysis and the dashboard.

## 3. What is in the repository

| Folder or file | Content |
|---|---|
| `healthcare_friction_etl/src/` | The pipeline scripts |
| `healthcare_friction_etl/tests/` | 34 automated tests |
| `healthcare_friction_etl/data/raw` | Input tables, never modified |
| `healthcare_friction_etl/data/curated` | Final 15 tables (facts, KPIs, dimension, question coverage) |
| `healthcare_friction_etl/docs/` | Catalog, plans, diagrams, reports and this manual |
| One folder or branch per person | Person 3 to 6 deliverables |

`data/processed` is not stored in the repository: the pipeline recreates it in
about 6 seconds.

## 4. What you need

- Windows, macOS or Linux with **Python 3.11 or newer** (the project was run on 3.13).
- The repository, downloaded with GitHub Desktop (it is private: ask the owner for access).
- For the cloud steps: an Azure Storage account and a Snowflake account.
- Nothing else is needed to read the results or open the dashboard page.

## 5. Quick start (about 5 minutes, no cloud needed)

Open a terminal in `healthcare_friction_etl` and run:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python src\run_pipeline.py
.venv\Scripts\python src\build_catalog.py
```

On macOS or Linux use `.venv/bin/python` instead of `.venv\Scripts\python`.
(On Windows, calling the virtual environment's `python` directly avoids the
PowerShell activation block.)

Expected: `34 passed`, then the pipeline finishes in a few seconds and
`docs/data_catalog.md` is written.

## 6. Step by step

### 6.1 Run the tests
`python -m pytest`. Tests marked "real data" are skipped automatically when
`data/raw` is absent. A passing run shows `34 passed`.

### 6.2 Run the pipeline
`python src/run_pipeline.py` reads `data/raw`, checks every table, writes
`data/processed`, then builds the 15 curated tables in `data/curated`.

- Each script **stops with an error** if a quality check fails, before writing anything.
- Re-running is safe: the target folder is deleted first, so rows are never duplicated.
- Nothing is dropped from the data. Questionable rows are flagged, and codes such as
  -9, -8 and -7 become null with a status column that says why.

### 6.3 Build the data catalog
`python src/build_catalog.py` writes `docs/data_catalog.md` and `.json`: every table,
its columns, types, row counts and partitions. It is the project's replacement for
the AWS Glue crawler and needs no cloud service.

### 6.4 Upload to Azure Storage
1. In PowerShell, set the connection string for this window only:
   `$env:AZURE_STORAGE_CONNECTION_STRING = "<connection string>"`
   It is a secret: never put it in a file, in GitHub or in a chat.
2. Check first: `python src/upload_azure.py --container healthcare-friction --dry-run`
3. Upload: the same command without `--dry-run`. 40 files (about 52.6 MB) go to the
   folders `raw/`, `processed/` and `curated/`. The old copy is replaced first.

To share the data with someone, give them a **SAS token** (Read and List, with an
expiry date). Never give the account key.

### 6.5 Load the data into Snowflake (Person 3)
1. Run `snowflake_load.sql` from top to bottom, with an account administrator role.
2. The first time only, accept the Azure consent link shown by
   `DESC STORAGE INTEGRATION AZURE_HEALTHCARE_INT` and give the Snowflake app the
   role **Storage Blob Data Reader** on the storage account.
3. The script creates the schemas `STAGING`, `DW` and `MART`, loads the 15 curated
   tables, and builds `DIM_HOUR` and `DIM_DATE` inside Snowflake.
4. Check the row counts printed at the end against `docs/data_catalog.md`.

It can be run again: each table is emptied before it is reloaded.

### 6.6 Run the analytics (Person 4)
1. In Snowflake run the six `SELECT` statements in `export_queries.sql` and save
   each result as the CSV named in its comment, inside the `data/` folder of the
   analytics project. These files are patient-level: do not commit them.
2. `pip install -r requirements.txt`, then open `Healthcare_Analysis.ipynb` and choose
   **Run All**.
3. Read `Findings.md` and the tables and charts in `results/`.
4. To cross-check, run `Healthcare_KPIs.sql` in Snowflake and compare its numbers.

### 6.7 Run the simulation (Person 5)
```
python -m pip install -r requirements.txt
python simulation.py --engine simpy
python -m unittest -v
```
It compares four scenarios of one outpatient doctor queue (baseline, one more
doctor, redistributed appointments, both). Results are written to `results/` as
CSV files and charts. **All simulation numbers come from assumptions, not from
hospital data**, and every chart must say so.

### 6.8 Open the dashboard (Person 6)
Open the dashboard HTML file in any browser. Tabs: Overview, ED waits, OPD stages,
LAB activities, Simulation scenarios. The buttons at the top right switch the
language (English or Arabic) and the light or dark theme. Hover over a bar for the
exact values. The Power BI file is the separate deliverable of Person 6.

## 7. How to read the numbers

Read this before quoting any result.

| Number | What it really is | What it is not |
|---|---|---|
| ED wait (NHAMCS) | Time to first physician, APRN or PA contact | Time to a doctor only |
| ED length of visit | Total time in the ED | A waiting time |
| MIMIC demo | 222 visits, total ED stay only | A source of waiting times |
| OPD stage interval | A recorded interval between events | A verified queue wait |
| Lab interval | Elapsed workflow time in the PCR logs | Staff busy time, or proof of a cause |
| Lab steps `timeout`, `Sleep` | System steps of the workflow | Patient waiting |
| Early departure | An ED flag in the sample | A full treatment funnel |
| NHAMCS counts | Unweighted sample counts | National rates |
| Simulation results | What the model gives for its assumptions | Predictions for a real hospital |

Also remember: the three sources (NHAMCS and MIMIC, HospitalOPD, PCR lab) are
different populations and are **never joined by patient**.

## 8. Troubleshooting

| Problem | Cause | What to do |
|---|---|---|
| PowerShell refuses `Activate.ps1` | Script execution is disabled | Run `.venv\Scripts\python` directly |
| `ModuleNotFoundError` (for example `pyarrow`) | Packages not installed in the project environment | `.venv\Scripts\python -m pip install -r requirements.txt` |
| VS Code underlines imports in yellow | Editor not using `.venv`, and `src` not on its path | Select the `.venv` interpreter and add `"python.analysis.extraPaths": ["src"]`; the tests still pass |
| Upload says the connection string is missing | The variable is set per terminal window | Set `$env:AZURE_STORAGE_CONNECTION_STRING` again in the current window |
| `RequestDisallowedByAzure` | The student subscription allows only some regions | Create the resource in an allowed region (the project uses Italy North) |
| Synapse cannot be created | Student subscription policy | Use the Python catalog (`build_catalog.py`); run `src/make_synapse_sql.py` if a subscription that allows it becomes available |
| Snowflake `START_TIME` shows years like 56133571 | Timestamp unit misread while loading | Use `START_DATE` and `START_HOUR`; Person 3 reloads the column |
| GitHub Desktop shows no changed files | Files not copied into the repository folder, or ignored by `.gitignore` | Copy them into the cloned folder and check `.gitignore` |
| The dashboard has no ED data | Old results file | Use the newest `results/` from Person 4 |

The full list is in `bug_report.md`.

## 9. Security

- Never commit or share the storage account key, a connection string, a password
  or a SAS token. If one is exposed, delete or regenerate it.
- Do not commit the Snowflake exports (`ed.csv`, `opd.csv`, `lab.csv`).
- The repository is private. Add collaborators in Settings, and give each person a
  branch of their own.

## 10. Glossary

| Term | Meaning |
|---|---|
| ED | Emergency department |
| OPD | Outpatient department |
| NHAMCS | CDC survey of US emergency visits (2019 to 2022) |
| MIMIC-IV-ED demo | Small de-identified ED dataset |
| PCR lab logs | Event logs of a laboratory workflow |
| Raw, processed, curated | The three layers: as received, cleaned and typed, analysis-ready |
| Fact table | One row per visit or interval |
| Dimension table | Descriptive lookup (source, hour, date) |
| KPI | Key performance indicator, such as a median wait |
| Median, P90 | Half of the values are below the median; 90% are below the P90 |
| LWBS | Left without being seen |
| ADLS Gen2 | Azure storage type with folders (the S3 equivalent) |
| SAS token | A temporary, limited access link to cloud storage |

## 11. Where to find more

| Need | File |
|---|---|
| Roles, requirements, risks | `project_documentation.md` |
| Plan, timeline, KPIs | `project_planning.md` |
| Diagrams | `uml_diagrams.md`, `project_uml_diagrams.md`, `project_architecture_diagrams.md`, `data_flow_diagram.md`, `deployment_diagram.md` |
| Tests | `test_plan.md` |
| Problems found and fixed | `bug_report.md` |
| Tables and columns | `data_catalog.md` |
