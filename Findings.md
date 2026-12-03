# Person 4: Findings

All numbers come from the Snowflake exports in `data/` and are reproduced by `Healthcare_Analysis.ipynb`. Counts are unweighted; they describe the sample, not national rates.

## Emergency department (NHAMCS 2019-2022)
- 66,573 visits; 56,485 have a valid wait (`reported`). Median wait to first provider contact is 14 min and the P90 is 83 min.
- By year (median / P90 wait, min): 2019: 15 / 97; 2020: 11 / 62; 2021: 14 / 82; 2022: 14 / 91.
- Longest P90 wait among triage levels: level_3 (88 min, n = 19,983). The groups 'unknown_or_blank' and 'other_code_check_codebook' are data-quality groups, not triage levels, and are left out of this comparison.
- Early departure flag: 3.43% of NHAMCS visits (2,283).
- MIMIC demo (222 visits) has no wait time; its total ED stay is not comparable with a wait.

## Outpatient department
- Values are recorded stage intervals, not verified queue waits. lab: median 126, P90 503 min (n = 12,156); imaging: median 3, P90 9 min (n = 5,026); prescription: median 0, P90 7 min (n = 50,501); pharmacy: median 1, P90 2 min (n = 226).
- Most prescription and imaging intervals are 0 minutes, so a single overall mean is misleading; read each stage separately.

## Laboratory (PCR workflow logs)
- Only four activities are explicit waits: Wait for plate validation (median 165.1, P90 426.9 min); Wait for finished plate (median 6.2, P90 20.4 min); Wait for sample delete (median 5.2, P90 17.1 min); Wait for sample (median 0.1, P90 0.3 min).
- Activities such as `timeout` and `Sleep` are system steps, not patient waiting, and are excluded from the wait ranking.

## Highest P90 among OPD stages and lab wait activities (min 10 intervals)
- lab (OPD stage (recorded interval)): P90 503 min, median 126 min, n = 12,156. The minimum count of 10 is an analyst choice, not a clinical standard.

## Limits
- No staff roster or capacity data exists, so utilization cannot be measured; staffing adequacy is not established.
- The three sources are different populations and are never joined by patient.
- Simulation results (Person 5) are separate and use synthetic assumptions.
