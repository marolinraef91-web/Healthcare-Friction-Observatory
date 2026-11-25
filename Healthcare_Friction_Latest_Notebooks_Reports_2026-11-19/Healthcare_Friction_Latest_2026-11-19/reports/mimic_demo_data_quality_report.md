# MIMIC-IV-ED demo quality report

Snapshot: 2026-11-19. The user-supplied file is **MIMIC-IV-ED Demo v2.2**, confirmed by an exact match to the published SHA-256. Full restricted MIMIC access is unavailable.

It contains 222 visits for 64 patients. Median total ED stay is 350.5 minutes. This is exit minus entry, not door-to-doctor wait. MIMIC dates are de-identified; do not compare their calendar dates with unrelated sources.

| disposition | visits |
| --- | --- |
| ADMITTED | 150 |
| HOME | 60 |
| TRANSFER | 5 |
| OTHER | 2 |
| LEFT AGAINST MEDICAL ADVICE | 2 |
| LEFT WITHOUT BEING SEEN | 2 |
| ELOPED | 1 |

5 visits have explicit LWBS, against-medical-advice or eloped dispositions. These are distinct categories, retained in full. A missing hadm_id occurs in 50 visits and is not treated as abandonment. The demo is small and selected; its descriptive results are not representative estimates. It contains no doctor-contact, lab workflow, roster or device-capacity data.

[MIMIC-IV-ED Demo](https://physionet.org/content/mimic-iv-ed-demo/2.2/), [published checksums](https://physionet.org/files/mimic-iv-ed-demo/2.2/SHA256SUMS.txt).

## Fresh validation checks

| source | rule | severity | affected | status |
| --- | --- | --- | --- | --- |
| mimic_demo | duplicate_stay_id | error | 0 | PASS |
| mimic_demo | exact_duplicate_rows | error | 0 | PASS |
| mimic_demo | invalid_entry_exit_timestamp | error | 0 | PASS |
| mimic_demo | missing_expected_fields | error | 0 | PASS |
| mimic_demo | missing_hospital_admission_link | flag | 50 | REVIEW |
| mimic_demo | missing_stay_or_patient_id | error | 0 | PASS |
| mimic_demo | negative_ed_stay | error | 0 | PASS |