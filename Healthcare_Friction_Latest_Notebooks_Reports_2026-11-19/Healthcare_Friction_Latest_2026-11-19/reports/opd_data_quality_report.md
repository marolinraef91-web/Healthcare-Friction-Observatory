# HospitalOPD quality report

Snapshot: 2026-11-19. The publisher describes these as anonymized observational outpatient records; this project has not independently verified the originating hospital or exact operational meaning of every timestamp.

62,422 source rows contain 39,442 patient IDs and 49,912 appointments. Stage extraction produces 123,976 source record variants and 148,698 raw-row/stage associations. Variants are not automatically independent services.

| stage | source_rows | natural_ids | record_variants | ids_linked_to_multiple_visits | ids_with_multiple_payloads | eligible_nonnegative_intervals |
| --- | --- | --- | --- | --- | --- | --- |
| appointment | 62422 | 49912 | 49912 | 0 | 0 | 0 |
| prescription | 62422 | 50568 | 50568 | 0 | 0 | 50501 |
| lab | 18029 | 17083 | 17838 | 606 | 630 | 12156 |
| imaging | 5523 | 5360 | 5360 | 60 | 0 | 5026 |
| pharmacy | 302 | 262 | 298 | 0 | 36 | 226 |

Known malformed timestamps, negative intervals and reused service IDs are retained and flagged. Ambiguous service-to-visit links have null case_key in prepared events; all original associations remain in lineage. Multiple payload variants and intervals preceding appointment anchors are excluded from default interval summaries. No timestamps were swapped or imputed.

| stage | recorded_appointments | all_appointments | recorded_pct |
| --- | --- | --- | --- |
| appointment | 49912 | 49912 | 100.000 |
| prescription | 49912 | 49912 | 100.000 |
| lab | 6370 | 49912 | 12.762 |
| imaging | 5323 | 49912 | 10.665 |
| pharmacy | 108 | 49912 | 0.216 |

Recorded service coverage is not an eligibility-based completion funnel. Sparse pharmacy records cannot establish dropout. Appointment and prescription timestamps do not establish actual physical arrival or first doctor contact. Raw field definitions, missingness and invalid timestamp counts are in opd_raw_dictionary_and_profile.csv.

[HospitalOPD v1](https://data.mendeley.com/datasets/j2hd2239dr/1).

## Fresh validation checks

| source | rule | severity | affected | status |
| --- | --- | --- | --- | --- |
| opd | appointment: natural_id_multiple_payloads | flag | 0 | PASS |
| opd | appointment: natural_id_multiple_visits | flag | 0 | PASS |
| opd | appointment_id: required_missing | data_error | 0 | PASS |
| opd | appointment_multiple_patients | data_error | 0 | PASS |
| opd | appointment_start_datetime: parse | data_error | 0 | PASS |
| opd | appointment_start_datetime: required_missing | data_error | 0 | PASS |
| opd | duplicate_business_row_excluding_record_no | flag | 4 | REVIEW |
| opd | duplicate_prepared_event_key | error | 0 | PASS |
| opd | exact_duplicate_rows | flag | 0 | PASS |
| opd | imaging: end_before_start | data_error | 0 | PASS |
| opd | imaging: natural_id_multiple_payloads | flag | 0 | PASS |
| opd | imaging: natural_id_multiple_visits | flag | 60 | REVIEW |
| opd | imaging: start_before_appointment | flag | 295 | REVIEW |
| opd | imaging_end_datetime: parse | data_error | 0 | PASS |
| opd | imaging_start_datetime: parse | data_error | 0 | PASS |
| opd | lab: end_before_start | data_error | 0 | PASS |
| opd | lab: natural_id_multiple_payloads | flag | 630 | REVIEW |
| opd | lab: natural_id_multiple_visits | flag | 606 | REVIEW |
| opd | lab: start_before_appointment | flag | 457 | REVIEW |
| opd | lab_end_datetime: parse | data_error | 4702 | REVIEW |
| opd | lab_start_datetime: parse | data_error | 0 | PASS |
| opd | patient_id: required_missing | data_error | 0 | PASS |
| opd | pharmacy: end_before_start | data_error | 0 | PASS |
| opd | pharmacy: natural_id_multiple_payloads | flag | 36 | REVIEW |
| opd | pharmacy: natural_id_multiple_visits | flag | 0 | PASS |
| opd | pharmacy: start_before_appointment | flag | 0 | PASS |
| opd | pharmacy_end_datetime: parse | data_error | 0 | PASS |
| opd | pharmacy_start_datetime: parse | data_error | 0 | PASS |
| opd | prescription: end_before_start | data_error | 52 | REVIEW |
| opd | prescription: natural_id_multiple_payloads | flag | 0 | PASS |
| opd | prescription: natural_id_multiple_visits | flag | 0 | PASS |
| opd | prescription: start_before_appointment | flag | 5 | REVIEW |
| opd | prescription_end_datetime: parse | data_error | 0 | PASS |
| opd | prescription_order_id: required_missing | data_error | 0 | PASS |
| opd | prescription_start_datetime: parse | data_error | 0 | PASS |
| opd | record_no: required_missing | data_error | 0 | PASS |
| opd | record_no_duplicate | data_error | 0 | PASS |