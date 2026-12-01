# Test Plan: Data Engineering & ETL

## 1. Scope

Tests cover the Python pipeline: the four ETL scripts, `build_curated.py`,
`build_catalog.py`, and the cloud helper scripts (`upload_azure.py`,
`make_synapse_sql.py`). They check that cleaning rules are applied, that nothing
is silently lost, and that the output matches the Step 1 results.

Out of scope: the Azure portal itself, Synapse (could not be created, see
`bug_report.md`), Snowflake loading, Power BI, and statistical interpretation.

## 2. Approach

| Level | What it checks | Example |
|---|---|---|
| Unit tests | One cleaning rule on a tiny hand-made table | `-9`, `-8`, `-7` become null with a status column |
| Real-data checks | The full script on the real Raw tables | Row count, no duplicate keys, all checks pass |
| Cross-checks against Step 1 | Our output equals the numbers Person 1 reported | NHAMCS waits match the Step 1 summary |
| Cloud helper tests | Upload and SQL generation logic, with a fake storage container | Old blobs are deleted before upload, nested folders first |
| Manual verification | Things automated tests cannot see | Catalog row counts, file counts in the Azure container |

Real-data tests are skipped automatically when `data/raw` is absent, so the suite
also runs on a machine without the data.

## 3. How to run

```
pip install -r requirements.txt
python -m pytest
```

Expected result: **34 passed**.

## 4. Test cases

| Area | Test | Expected outcome |
|---|---|---|
| NHAMCS | `test_negative_codes_become_null_with_status` | Negative codes become null, `wait_status` says why |
| NHAMCS | `test_wait_longer_than_visit_is_flagged_not_dropped` | Row kept, `wait_exceeds_visit` is true |
| NHAMCS | `test_triage_unknown_codes_are_not_levels` | Unknown triage codes are not treated as levels |
| NHAMCS | `test_early_departure_flags` | Early-departure columns are boolean and combined correctly |
| NHAMCS | `test_check_catches_duplicate_case_key` | Duplicate key stops the script with an error |
| NHAMCS | `test_real_data_passes_all_checks` | 66,573 rows, all checks pass |
| MIMIC | `test_minutes_and_flags` | Stay minutes computed, flags set |
| MIMIC | `test_check_catches_exit_before_entry` | Exit before entry is caught |
| MIMIC | `test_real_data_passes_all_checks` | 222 rows, all checks pass |
| OPD | `test_end_status_and_elapsed` | `end_status` and `elapsed_minutes` correct |
| OPD | `test_labels_trimmed_and_unparseable_end_kept` | Unparseable end times kept, never guessed |
| OPD | `test_visit_dates_parsed` | Visit dates parsed |
| OPD | `test_real_data_passes_all_checks` | 49,912 visits, all checks pass |
| PCR | `test_mixed_timestamp_formats_parse_to_utc` | Mixed formats all parse to UTC |
| PCR | `test_activity_trimmed_and_instance_flag` | Activity names trimmed, instance flag set |
| PCR | `test_interval_elapsed_recomputed` | Elapsed time recomputed from timestamps |
| PCR | `test_engine_abandoned_flag` | `engine_abandoned` flagged as a system state |
| PCR | `test_real_data_passes_all_checks` | 6,339 processes, all checks pass |
| Curated | `test_fact_ed_visits_has_both_sources` | NHAMCS and MIMIC rows both present (66,795) |
| Curated | `test_ed_waits_match_step1_summary` | ED waits equal Step 1 summary |
| Curated | `test_opd_tables` | OPD fact and KPI tables built |
| Curated | `test_lab_bottleneck_is_plate_validation_wait` | Lab bottleneck matches Step 1 finding |
| Curated | `test_documentation_tables` | `dim_source` and `question_coverage` built |
| Catalog | `test_catalog_finds_tables_columns_and_partitions` | Tables, columns and partitions discovered |
| Cloud | `test_list_files_mirrors_local_layout` | Upload list mirrors local folders |
| Cloud | `test_list_files_skips_missing_layers` | Missing layers are skipped without error |
| Cloud | `test_delete_layer_empties_nested_folders` | Nested folders deleted deepest first |
| Cloud | `test_sql_has_a_view_for_every_table` | One SQL view per table |
| Cloud | `test_partitioned_tables_expose_partition_column` | Partition column visible in the view |
| Cloud | `test_quotes_are_escaped_inside_exec` | Quotes escaped in generated SQL |
| Cloud | `test_bad_storage_account_names_rejected` | Invalid account names rejected |

## 5. Manual verification (done)

| Check | Result |
|---|---|
| Row counts Raw vs Processed (`build_catalog.py`) | Both 763,934 rows, nothing lost in cleaning |
| Curated tables | 15 tables, 185,218 rows |
| Upload to Azure (`--dry-run`, then real) | 40 files, 52.6 MB, 8 raw + 17 processed + 15 curated |
| Re-run of upload | Old copy removed first, no duplicates |

## 6. Entry and exit criteria

- Entry: `data/raw` contains the 8 Step 1 tables; dependencies installed.
- Exit: `pytest` reports 0 failures; every ETL script finishes without a failed
  check; the catalog shows equal row counts for Raw and Processed.

## 7. Known gaps

- Cloud tests use a fake container; the real upload was verified manually.
- Synapse views are generated and tested as SQL text only; they were never
  executed because the workspace could not be created.
- No performance test beyond the measured full run (about 6 seconds).
