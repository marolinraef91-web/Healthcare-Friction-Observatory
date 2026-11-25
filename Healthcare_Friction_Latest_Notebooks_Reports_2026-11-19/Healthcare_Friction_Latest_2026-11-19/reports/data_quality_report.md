# Healthcare Friction Observatory: current data quality report

Updated **2026-11-19** from the files available in this project. This revision supersedes the mixed-source v3 notebooks and reports for the current real-data-only requirement. It is an update of existing downloads, not a claim that newer publisher releases were collected.

## Current scope

Exactly **four observed-data sources** are included. The MIMIC demo has now been incorporated into both the notebooks and reports. Full restricted MIMIC files are unavailable. Synthetic radiology, Synthea and emergency-simulation records are excluded from this package. HospitalOPD and PCR are treated according to their publishers' observational descriptions, not as independently audited hospital systems.

| name | source_rows | row_unit | nature |
| --- | --- | --- | --- |
| CDC NHAMCS ED 2019-2022 | 66573 | sampled ED visits | observed_sampled_ed_visits |
| PCR Lab Data | 317905 | event documents | publisher_reported_anonymized_observational |
| HospitalOPD v1 | 62422 | wide source rows | publisher_reported_anonymized_observational |
| MIMIC-IV-ED Demo v2.2 | 222 | ED visits | real_deidentified_demo_subset |

## Findings and limitations

- CDC: 66,573 sampled visits; 669 explicitly left before treatment completion; 2,283 distinct visits have at least one early-departure flag. Category counts overlap. These are unweighted sample descriptions, not national rates.
- PCR: 317,905 event documents; 50,309 accepted paired activity intervals. Long plate-validation waits identify a workflow delay; neither a cause nor a patient dropout outcome is established.
- HospitalOPD: 49,912 appointments. Malformed timestamps, ambiguous service linkage and limited pharmacy coverage prevent treating recorded stage counts as a treatment-completion funnel.
- MIMIC demo: 222 visits for 64 patients; 5 explicit early-departure dispositions; median total ED stay 350.5 minutes. Total stay is not waiting before a doctor.

## Can the original questions be answered?

| question | status | evidence_limit |
| --- | --- | --- |
| 1. Wait before seeing a doctor | PARTIAL | CDC reports first physician/APRN/PA contact; no verified doctor-only timestamp. |
| 2. Department with longest queue wait | NOT ESTABLISHED | No comparable linked department queue measurements for one real hospital. |
| 3. Laboratory bottleneck | PARTIAL | Observed named workflow delays; no evidence establishing staffing/equipment cause. |
| 4. Patients not completing treatment | SUPPORTED WITH LIMITED SCOPE | Explicit ED early departures in CDC and MIMIC demo; not a full hospital treatment funnel or later adherence. |
| 5. Enough staff/equipment | NOT ESTABLISHED | Missing linked real rosters/capacity and an agreed service target. |
| 6. Adding staff/equipment | NOT ESTABLISHED | No observed intervention or validated model based on adequate real inputs. |

**All six original questions are not fully answered.** More unrelated records do not establish one complete hospital journey or a real staffing intervention effect. No synthetic findings have been substituted for the missing evidence.

## Quality checks

All 15 included raw files are hash-verified. CDC hashes establish local file integrity; they are not publisher signatures. PCR and MIMIC demo have checked published checksums. Raw data are preserved unchanged.

The fresh preparation produced 172 aggregated checks. Hard structural/integrity failures: 0. Rules flagging source data for review: 27. Zero hard failures does **not** mean no data errors: OPD malformed/negative intervals and other issues remain explicitly flagged and excluded where necessary.

| source | rule | severity | affected | status |
| --- | --- | --- | --- | --- |
| 2019 | departure_flag_overlap | flag | 15 | REVIEW |
| 2019 | wait_blank_minus9 | flag | 2648 | REVIEW |
| 2019 | wait_not_applicable_minus7 | flag | 464 | REVIEW |
| 2020 | departure_flag_overlap | flag | 24 | REVIEW |
| 2020 | wait_blank_minus9 | flag | 1528 | REVIEW |
| 2020 | wait_not_applicable_minus7 | flag | 358 | REVIEW |
| 2021 | departure_flag_overlap | flag | 22 | REVIEW |
| 2021 | wait_blank_minus9 | flag | 1887 | REVIEW |
| 2021 | wait_not_applicable_minus7 | flag | 450 | REVIEW |
| 2022 | departure_flag_overlap | flag | 28 | REVIEW |
| 2022 | wait_blank_minus9 | flag | 2173 | REVIEW |
| 2022 | wait_not_applicable_minus7 | flag | 580 | REVIEW |
| mimic_demo | missing_hospital_admission_link | flag | 50 | REVIEW |
| opd | duplicate_business_row_excluding_record_no | flag | 4 | REVIEW |
| opd | imaging: natural_id_multiple_visits | flag | 60 | REVIEW |
| opd | imaging: start_before_appointment | flag | 295 | REVIEW |
| opd | lab: natural_id_multiple_payloads | flag | 630 | REVIEW |
| opd | lab: natural_id_multiple_visits | flag | 606 | REVIEW |
| opd | lab: start_before_appointment | flag | 457 | REVIEW |
| opd | lab_end_datetime: parse | data_error | 4702 | REVIEW |
| opd | pharmacy: natural_id_multiple_payloads | flag | 36 | REVIEW |
| opd | prescription: end_before_start | data_error | 52 | REVIEW |
| opd | prescription: start_before_appointment | flag | 5 | REVIEW |
| pcr | activity_instances_without_unique_start_complete_pair | flag | 33481 | REVIEW |
| pcr | duplicate_operational_payload | flag | 197 | REVIEW |
| pcr | lifecycle_rows_without_activity_instance | flag | 13344 | REVIEW |
| pcr | out_of_timestamp_order_adjacent | flag | 50264 | REVIEW |

Four individual source reports contain full checks and interpretation. `prepared_data_dictionary_and_profile.csv` lists missingness for every prepared field; the raw profiles describe all selected source files. `independent_verification.json`, produced by notebook 02, checks source-to-output preservation and interval lineage separately from preparation. `notebook_execution.json`, written by the execution runner, records actual Jupyter-kernel execution results.

## Prepared files

| file | rows | columns | compressed_mib |
| --- | --- | --- | --- |
| mimic_demo_visits.csv.gz | 222 | 16 | 0.008 |
| nhamcs_visits.csv.gz | 66573 | 45 | 1.429 |
| opd_event_lineage.csv.gz | 148698 | 5 | 3.147 |
| opd_events.csv.gz | 123976 | 22 | 5.113 |
| opd_visits.csv.gz | 49912 | 7 | 0.732 |
| pcr_activity_intervals.csv.gz | 50309 | 14 | 2.628 |
| pcr_events.csv.gz | 317905 | 12 | 6.873 |
| pcr_processes.csv.gz | 6339 | 13 | 0.565 |

These are separate source tables; no cross-source patient join or combined funnel is created. The PCR event stream and interval table represent the same source at different grains. The OPD event table contains deduplicated record variants with raw-row lineage. Source-prefixed keys keep populations distinct.

## Deliverables and running them

1. `notebooks/01_real_data_collection_and_exploration.ipynb` regenerates preparation and reports from included raw files for all four sources.
2. `notebooks/02_real_data_quality_and_coverage.ipynb` independently checks the prepared outputs and shows current quality and coverage.
3. This report and the four source-specific reports are provided as Markdown and HTML. Dictionaries, audit CSVs, source URLs and hashes are included.

Extract the complete ZIP first. Install requirements.txt if needed, then run notebook 01 followed by 02. The notebooks resolve the extracted package by its data/metadata/source_manifest.json file and do not depend on the earlier folders. In Colab, upload and extract the ZIP, then open the notebooks. Local Jupyter-kernel execution is checked; the Colab UI itself is not tested. Large CSV.gz files can be read directly with Pandas and chunksize=50000. No new download or credentialed login is required for the included data.

## Attribution

CDC/NCHS: NHAMCS 2019–2022 public-use ED files. PCR: Greschner, Jan André (2024), PCR Lab Data, CC BY 4.0. HospitalOPD: batool, komal; Mehmood, Arshad; Zafar, Saad (2026), HospitalOPD v1, CC BY 4.0. MIMIC-IV-ED Demo v2.2: Johnson and colleagues (2023), Open Database License v1.0. Exact source URLs are in source_catalog.csv and data/metadata/source_manifest.json; the MIMIC file is the openly available demo, not restricted full-release data.
