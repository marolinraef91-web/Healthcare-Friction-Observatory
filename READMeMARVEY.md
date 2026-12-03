# Person 4: Data Analytics & KPIs

Analysis of curated Snowflake tables: ED waiting time and length of visit, OPD stage intervals, and laboratory activity intervals. Counts are unweighted descriptions of the available sample.

## Files

| File | Purpose |
|---|---|
| `export_queries.sql` | Six read-only SELECT statements used to export the input files into `data/` |
| `Healthcare_Analysis.ipynb` | Python analysis, validation, KPI tables, bottleneck ranking, charts, and `Findings.md` generation |
| `Healthcare_KPIs.sql` | Read-only Snowflake queries using the same groupings and metric definitions as the notebook |
| `results/` | Previously generated aggregate CSV summaries and PNG charts; regenerate after exporting current data and running the notebook |
| `Findings.md` | Previously generated written findings; regenerate after running the notebook |
| `data/` | Empty input folder in this shared package. Export the six CSV files here before running the notebook |

## Run

1. Install dependencies: `pip install -r requirements.txt`.
2. In Snowflake, run each SELECT in `export_queries.sql`. Export each result using the filename in its comment: `ed.csv`, `opd.csv`, `lab.csv`, `coverage.csv`, `questions.csv`, and `sources.csv` into the `data/` folder.
3. Open `Healthcare_Analysis.ipynb` and choose **Run All**.
4. In Snowflake, run the SELECT statements in `Healthcare_KPIs.sql`. Compare each query with the corresponding notebook output:
   - ED by source/year/triage/arrival hour: `ed_by_source.csv`, `ed_by_year.csv`, `ed_by_triage_group.csv`, `ed_by_arrival_hour.csv`.
   - OPD by stage: `opd_stage_summary.csv`.
   - LAB by activity and explicit-wait flag: `lab_activity_summary.csv`.
   - LAB explicit waits by hour: `lab_explicit_wait_by_hour.csv`.

**Important:** The SQL file has been aligned by inspection with the notebook's groupings and definitions, but it has not been executed against your Snowflake account here. Do not report SQL/Python parity as verified until you run both and compare the outputs.

## Definitions

- **ED wait:** `WAIT_MINUTES_TO_PROVIDER` only where `WAIT_STATUS = 'reported'`; negative and non-finite values are excluded. For NHAMCS, this is time to first physician, APRN, or PA contact, not doctor-only.
- **ED length of visit:** `TOTAL_VISIT_MINUTES`. It is not a waiting time.
- **OPD stage interval:** `ELAPSED_MINUTES`, a recorded interval, not a verified queue wait. Stages are reported separately because many values are zero.
- **LAB:** PCR workflow logs. Only rows where `IS_WAIT_ACTIVITY = TRUE` are treated as explicit wait activities; system steps such as `timeout` and `Sleep` are not interpreted as patient waits.
- **Bottleneck ranking:** P90, with a minimum of 10 valid intervals. This threshold is an analyst choice, not a clinical standard.

## Data and privacy

The shared ZIP intentionally does **not** include patient-level CSV exports. Keep exported CSVs local and do not commit them to a public repository. The `.gitignore` excludes `data/*.csv`.

## Limits and timestamp note

- No staff roster or capacity denominator is included, so staff utilization and staffing adequacy cannot be measured.
- ED, OPD, and lab are different populations and are not linked by patient in this analysis.
- The OPD `START_TIME` field had a malformed load in an earlier export. Person 3 reconstructed it from `START_DATE` and `START_HOUR`, which yields the start of the hour only; original minutes and seconds cannot be recovered from those two fields. The current Person 4 notebook does not use OPD `START_TIME` for its KPIs or bottleneck ranking.
- These results do not include the simulation (Person 5), which uses synthetic assumptions.

## Existing results

The `results/` folder contains aggregate outputs generated from the earlier exported dataset. Treat them as previous-run outputs until you re-export the current Snowflake tables and run the notebook again. The notebook will overwrite these files and regenerate `Findings.md`.
