# Current data dictionaries

Snapshot: 2026-11-19. All included analysis uses four observed sources. The full MIMIC dataset is unavailable; only the verified demo is included. No synthetic records are included.

- `prepared_data_dictionary_and_profile.csv`: every prepared field, dtype, missing count, cardinality and definition.
- `nhamcs_raw_dictionary.csv` and `nhamcs_raw_profile.csv`: all raw columns for each CDC year; official category labels and PDFs are under data/metadata and data/raw.
- `opd_raw_dictionary_and_profile.csv`: raw OPD field definitions, missingness and parsing problems.
- `mimic_raw_dictionary_and_profile.csv`: all nine original MIMIC demo columns.
- `pcr_raw_field_presence.csv`: raw YAML event-field inventory. The source archive preserves nested descriptions and payloads. Process UUID, activity UUID, lifecycle and timestamp are the pairing fields; index.txt defines the process hierarchy.

Identifiers are source-local. Preserve original null/sentinel meanings. A missing optional stage is not dropout. Compare durations only within compatible populations and metric definitions. Gzip CSV tables overlap in underlying information; their row counts cannot be added as a patient total.
