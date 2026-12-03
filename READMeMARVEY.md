# Person 4 — Data Analytics & KPIs

## 1. Purpose
This component analyses the ED, OPD and laboratory tables exported from the project's Snowflake warehouse. It calculates descriptive KPIs, summarizes recorded patient-journey stages, ranks candidate bottlenecks within their own data domains, and creates CSV/PNG outputs for reporting and Power BI.

The ED, OPD and laboratory sources are separate populations and are not joined by patient in this analysis.

## 2. Package contents
- `export_queries.sql` — six read-only Snowflake SELECT queries and their expected CSV filenames.
- `Healthcare_Analysis.ipynb` — main KPI analysis, charts and `Findings.md` generation.
- `Healthcare_Journey_Resources.ipynb` — OPD stage-path and provider-interval analysis.
- `Healthcare_KPIs.sql` — Snowflake SQL KPI definitions for comparison with the notebook.
- `verify_sql_parity.py` — offline comparison of SQL metric definitions with notebook outputs using SQLite.
- `data/` — local input CSV folder; patient-level exports are intentionally not included in this package.
- `results/` — generated CSV summaries, charts and reports.
- `requirements.txt` — Python dependencies.

## 3. System requirements

### Software
- Python 3.10+ recommended.
- pandas, numpy, matplotlib and Jupyter (installed from `requirements.txt`).
- Snowflake account/role with permission to run the read-only SELECT queries, if exporting directly from Snowflake.
- Power BI Desktop is optional for dashboard development.
- Excel or another CSV viewer is optional.

### Hardware
- 4 GB RAM minimum recommended; 8 GB recommended for smoother notebook execution on larger exports.
- Free disk space for six CSV exports and generated results.
- No GPU is required.

## 4. Installation
From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If using an existing Python installation, `python -m pip install -r requirements.txt` is sufficient. If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for this terminal only. On macOS/Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`.

## 5. Configuration and input data

1. Connect to the authorized project Snowflake account.
2. Open `export_queries.sql` and execute the six SELECT statements against the project database.
3. Export each result to the exact filename below, in this component's `data/` directory:

| Query source | Required local filename |
|---|---|
| `DW.FACT_ED_VISITS` | `ed.csv` |
| `DW.FACT_OPD_STAGE_INTERVALS` | `opd.csv` |
| `DW.FACT_LAB_ACTIVITY_INTERVALS` | `lab.csv` |
| `MART.KPI_OPD_COVERAGE` | `coverage.csv` |
| `MART.QUESTION_COVERAGE` | `questions.csv` |
| `DW.DIM_SOURCE` | `sources.csv` |

The six exports are required by the main notebook. Use current exports from the current Snowflake load. Do not commit patient-level exports or credentials to a public repository; the package's `.gitignore` excludes `data/*.csv`.

## 6. Execution guide

Run the main analysis from this directory:

```powershell
jupyter notebook
```

Open `Healthcare_Analysis.ipynb` and select **Run All**. The notebook writes KPI tables, summaries, charts and findings under `results/`.

Run the companion OPD journey/provider analysis after the six files have been exported:

Open `Healthcare_Journey_Resources.ipynb` and select **Run All**. It reads `data/opd.csv` and `data/coverage.csv` and writes `journey_*` and `provider_*` outputs plus `Findings_journey_resources.md`.

Run the offline SQL-definition parity check:

```powershell
python verify_sql_parity.py
```

This checks the SQL definitions against the exported CSVs in SQLite. It is not a substitute for executing `Healthcare_KPIs.sql` in Snowflake. For full SQL verification, execute the read-only queries in Snowflake and compare their results with the corresponding notebook outputs.

### Main output files
- `results/KPI_Results.csv`
- `results/ed_by_source.csv`
- `results/ed_by_year.csv`
- `results/ed_by_triage_group.csv`
- `results/ed_by_arrival_hour.csv`
- `results/opd_stage_summary.csv`
- `results/lab_activity_summary.csv`
- `results/lab_explicit_wait_by_hour.csv`
- `results/bottleneck_ranking.csv`
- `results/` PNG charts and generated findings.
- The companion notebook generates `journey_*` and `provider_*` files.

## 7. KPI definitions and interpretation
- ED wait uses `WAIT_MINUTES_TO_PROVIDER` only when `WAIT_STATUS = 'reported'`; this is time to first physician/APRN/PA contact, not doctor-only.
- ED `TOTAL_VISIT_MINUTES` is total visit length, not waiting time.
- OPD `ELAPSED_MINUTES` is a recorded stage interval, not a verified queue wait. A missing stage is not necessarily a skipped stage.
- Laboratory `ELAPSED_MINUTES` is a workflow interval. Only `IS_WAIT_ACTIVITY = TRUE` is treated as an explicit wait activity; system actions such as `timeout` and `Sleep` are not patient waits.
- Bottleneck ranking uses P90 and a minimum of 10 valid intervals as an analyst threshold, not a clinical standard. OPD stages and laboratory explicit waits are separate domains and must not be compared as if they were the same measure.
- No staff roster/capacity denominator is included, so actual staff utilization or staffing adequacy cannot be measured.
- These are descriptive sample metrics, not national estimates or proof of causal bottlenecks.

## 8. API documentation
No REST/GraphQL API is implemented. The component's interfaces are Snowflake SQL exports, local CSV files and Python/Jupyter notebooks. The SQL files contain read-only queries; no service endpoint is exposed.

## 9. Executable files and deployment
No compiled `.exe`, `.jar` or `.apk` is supplied. The component is run locally with Python/Jupyter. Power BI Desktop can import the generated CSVs, but this repository does not contain a published Power BI report, workspace URL or deployed web/mobile app. Access to Snowflake requires the project's authorized account; do not publish its private URL or credentials.

## 10. Troubleshooting
- `FileNotFoundError`: check that all six CSV files are in `data/` and filenames match the table above exactly.
- Missing column / assertion error: re-export from the current Snowflake tables and compare the column names with the notebook's required fields.
- Unexpected OPD journey ordering: the companion notebook validates `START_TIME`; use a fresh export after the Person 3 timestamp correction. Same-minute timestamps cannot establish order.
- Empty result: inspect source coverage and valid-status filters before concluding that a service has no activity.
- Notebook import error: activate the intended environment and reinstall `requirements.txt`.

## 11. Dashboard handoff
For Power BI, start with `KPI_Results.csv`, `ed_by_source.csv`, `ed_by_arrival_hour.csv`, `opd_stage_summary.csv`, `lab_activity_summary.csv` and `bottleneck_ranking.csv`. Use `journey_*` / `provider_*` outputs only for the journey/provider page and clearly label their interval-based limitations. Keep Person 5 simulation outputs on a separate page labelled **Simulated / Synthetic Assumptions**; they are not observed hospital KPIs.
