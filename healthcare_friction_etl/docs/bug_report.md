# Bug and Issue Report: Data Engineering & ETL

Issues found while building and deploying the pipeline, with their resolution.

| # | Area | Issue | Cause | Resolution | Status |
|---|---|---|---|---|---|
| 1 | Setup | `Activate.ps1` blocked in PowerShell | Execution policy disables scripts | Run `.venv\Scripts\python` directly | Closed |
| 2 | ETL | PCR rows with the text `NA` became null | pandas treats `NA` as missing by default | Read with `keep_default_na=False, na_values=['']` | Closed |
| 3 | ETL | PCR timestamps in mixed formats failed to parse | Source mixes several date formats | Parse with `format="mixed", utc=True`, test added | Closed |
| 4 | ETL | OPD lab end times that cannot be read (4,643) | Free-text values in the source | Keep the row, set `end_status = unparseable`, keep original text in `end_raw`; never guess | Closed |
| 5 | ETL | Re-running a script duplicated rows | New part files added next to old ones | `write_parquet` deletes the target folder first | Closed |
| 6 | Upload | "No files" error in `upload_azure.py` | Raw tables not copied into `data/raw` | Copy the 8 Step 1 tables into `data/raw` | Closed |
| 7 | Upload | "Connection string missing required connection details" | The Access key was pasted instead of the Connection string | Use the Connection string from Access keys | Closed |
| 8 | Upload | "env var not set" in a new window | Environment variable lives only in one PowerShell window | Set `AZURE_STORAGE_CONNECTION_STRING` again in each session | Closed |
| 9 | Upload | A stale `processed/nhamcs_visits.parquet` from an old script was uploaded | Old output left in `data/processed` | Deleted locally, re-uploaded: 40 files | Closed |
| 10 | Upload | `DirectoryIsNotEmpty` when deleting old blobs | ADLS Gen2 lists folders as blobs and cannot delete a non-empty folder | Delete in reverse alphabetical order (deepest first); test with a fake hierarchical container added | Closed |
| 11 | Tests | A test expected 6 deleted items instead of 5 | Wrong arithmetic in the test, code was correct | Test corrected; suite green (34 passed) | Closed |
| 12 | Azure | `RequestDisallowedByAzure` on Storage / Data Factory | Azure for Students policy allows only some regions (Poland Central, West Europe not allowed) | Use an allowed region (Italy North) | Closed |
| 13 | Azure | Storage validation showed RA-GRS replication | Default redundancy | Set to LRS | Closed |
| 14 | Azure | Synapse workspace could not be created | Germany West Central: `SqlServerRegionDoesNotAllowProvisioning`; Spain Central: `UnsupportedRegion` (Synapse not enabled for the subscription) | Replaced by `build_catalog.py` (Python data catalog). SQL generator `src/make_synapse_sql.py` kept; the generated SQL file is not delivered | Workaround |
| 15 | Security | An account key was pasted in a chat | Key and Connection string are secrets | Never commit or share keys: the connection string is set as an environment variable only (README warning), and access is shared with a SAS token (Read and List only). The exposed key belonged to an old account that is no longer used | Closed |
| 16 | Git | Data folder and Parquet files blocked from commit | `.gitignore` listed `data/` and `*.parquet` | Allow `data/raw` and `data/curated`, keep `data/processed/` ignored | Closed |
| 17 | Snowflake | `START_TIME` in `fact_opd_stage_intervals` shows years like 56133571 after loading | The Parquet timestamp unit was read wrongly by Snowflake (microseconds taken as seconds). `START_DATE` and `START_HOUR` are correct | Person 3 reloads with a corrected timestamp (convert in the COPY or write timestamps in milliseconds); until then use `START_DATE` and `START_HOUR` only | Open |
| 18 | Analytics | Person 4's first notebook produced no ED KPIs | The code guessed column names (`WAIT_MINUTES`, `LOS_MINUTES`) instead of the real `WAIT_MINUTES_TO_PROVIDER` and `TOTAL_VISIT_MINUTES`; the ED block was skipped without an error. The headline OPD mean and median also mix stages with different meanings | Use the real column names, compute ED KPIs, report OPD per stage with P90, compare with the `MART.KPI_*` tables | Fixed in the new notebook (uploaded). Offline SQL-vs-notebook check: 7 of 7 groupings match (`verify_sql_parity.py`). Stays open until `Healthcare_KPIs.sql` is run in Snowflake and compared |
| 19 | Simulation | Person 5's test log shows the engine-equivalence test skipped, but the README says all 4 passed | SimPy was not installed when `test_results.txt` was produced | Install SimPy, rerun `python -m unittest -v`, replace `test_results.txt`. Results stay labelled as synthetic assumptions | Open |
| 20 | Editor | VS Code shows "Import could not be resolved" in the test files | The editor does not use the project `.venv` and does not know `src` is an import folder. The tests themselves pass (34 of 34) | Select the `.venv` interpreter and add `python.analysis.extraPaths: ["src"]`; no code change | Closed |

## Open items

- Synapse (issue 14) remains a workaround, not a fix.
- Issues 17, 18 and 19 belong to Persons 3, 4 and 5 and are still open.
- The GitHub repository is private; a tool that downloads files by URL needs a
  token, or the repository must be made public if the data may be shared.
