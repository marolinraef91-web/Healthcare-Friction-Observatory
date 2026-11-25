# CDC NHAMCS quality report

Snapshot: 2026-11-19. Official observed ED survey data for 2019–2022, not a census. Four years are one source.

| year | sampled_visits | lwbs | lbtc | leftama | distinct_early_departure | overlapping_departure_flags | missing_disposition | disposition_conflicts | eligible_waits | wait_exceeds_visit | median_provider_wait_minutes | p95_provider_wait_minutes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2019 | 19481 | 222 | 154 | 190 | 551 | 15 | 208 | 0 | 16369 | 0 | 15.000 | 158.600 |
| 2020 | 14860 | 141 | 121 | 176 | 414 | 24 | 84 | 0 | 12974 | 0 | 11.000 | 102.000 |
| 2021 | 16207 | 243 | 173 | 176 | 570 | 22 | 131 | 0 | 13870 | 0 | 14.000 | 131.000 |
| 2022 | 16025 | 327 | 221 | 228 | 748 | 28 | 106 | 0 | 13272 | 0 | 14.000 | 146.000 |

WAITTIME refers to first physician/APRN/PA contact, not doctor-only. Raw -9 (blank) and -7 (not seen by these providers) remain preserved; derived waits are null. Waits exceeding known visit length are flagged and excluded. Disposition fields are checkboxes and may overlap. NODISP identifies an unanswered disposition item.

The distinct early-departure union is 2,283 sampled visits; 669 explicitly record leaving before treatment completion. Results here are unweighted sample descriptions. PATWT, CSTRATM and CPSUM are retained; population estimates need the survey design and reliability rules. Hospital IDs are not assumed stable across years. No first-provider timestamps were fabricated from month/day-of-week fields.

All original variables were reprofiled in nhamcs_raw_profile.csv, with official labels in nhamcs_raw_dictionary.csv and year-specific value-label JSON/codebooks in data/. Negative-code counts in the raw profile need field-specific interpretation.

[Official documentation](https://www.cdc.gov/nchs/nhamcs/documentation/index.html).

## Fresh validation checks

| source | rule | severity | affected | status |
| --- | --- | --- | --- | --- |
| 2019 | ADMITHOS_outside_binary_codes | error | 0 | PASS |
| 2019 | DIEDED_outside_binary_codes | error | 0 | PASS |
| 2019 | DOA_outside_binary_codes | error | 0 | PASS |
| 2019 | LBTC_outside_binary_codes | error | 0 | PASS |
| 2019 | LEFTAMA_outside_binary_codes | error | 0 | PASS |
| 2019 | LOV_unexpected_negative_code | error | 0 | PASS |
| 2019 | LWBS_outside_binary_codes | error | 0 | PASS |
| 2019 | NODISP_outside_binary_codes | error | 0 | PASS |
| 2019 | NOFU_outside_binary_codes | error | 0 | PASS |
| 2019 | OBSDIS_outside_binary_codes | error | 0 | PASS |
| 2019 | OBSHOS_outside_binary_codes | error | 0 | PASS |
| 2019 | OTHDISP_outside_binary_codes | error | 0 | PASS |
| 2019 | RETREFFU_outside_binary_codes | error | 0 | PASS |
| 2019 | RETRNED_outside_binary_codes | error | 0 | PASS |
| 2019 | TRANNH_outside_binary_codes | error | 0 | PASS |
| 2019 | TRANOTH_outside_binary_codes | error | 0 | PASS |
| 2019 | TRANPSYC_outside_binary_codes | error | 0 | PASS |
| 2019 | WAITTIME_unexpected_negative_code | error | 0 | PASS |
| 2019 | departure_flag_overlap | flag | 15 | REVIEW |
| 2019 | disposition_conflict | flag | 0 | PASS |
| 2019 | duplicate_visit_key | error | 0 | PASS |
| 2019 | invalid_visit_weight | error | 0 | PASS |
| 2019 | missing_required_variables | error | 0 | PASS |
| 2019 | missing_visit_key_component | error | 0 | PASS |
| 2019 | wait_blank_minus9 | flag | 2648 | REVIEW |
| 2019 | wait_exceeds_visit | flag | 0 | PASS |
| 2019 | wait_not_applicable_minus7 | flag | 464 | REVIEW |
| 2019 | zip_crc_error | error | 0 | PASS |
| 2020 | ADMITHOS_outside_binary_codes | error | 0 | PASS |
| 2020 | DIEDED_outside_binary_codes | error | 0 | PASS |
| 2020 | DOA_outside_binary_codes | error | 0 | PASS |
| 2020 | LBTC_outside_binary_codes | error | 0 | PASS |
| 2020 | LEFTAMA_outside_binary_codes | error | 0 | PASS |
| 2020 | LOV_unexpected_negative_code | error | 0 | PASS |
| 2020 | LWBS_outside_binary_codes | error | 0 | PASS |
| 2020 | NODISP_outside_binary_codes | error | 0 | PASS |
| 2020 | NOFU_outside_binary_codes | error | 0 | PASS |
| 2020 | OBSDIS_outside_binary_codes | error | 0 | PASS |
| 2020 | OBSHOS_outside_binary_codes | error | 0 | PASS |
| 2020 | OTHDISP_outside_binary_codes | error | 0 | PASS |
| 2020 | RETREFFU_outside_binary_codes | error | 0 | PASS |
| 2020 | RETRNED_outside_binary_codes | error | 0 | PASS |
| 2020 | TRANNH_outside_binary_codes | error | 0 | PASS |
| 2020 | TRANOTH_outside_binary_codes | error | 0 | PASS |
| 2020 | TRANPSYC_outside_binary_codes | error | 0 | PASS |
| 2020 | WAITTIME_unexpected_negative_code | error | 0 | PASS |
| 2020 | departure_flag_overlap | flag | 24 | REVIEW |
| 2020 | disposition_conflict | flag | 0 | PASS |
| 2020 | duplicate_visit_key | error | 0 | PASS |
| 2020 | invalid_visit_weight | error | 0 | PASS |
| 2020 | missing_required_variables | error | 0 | PASS |
| 2020 | missing_visit_key_component | error | 0 | PASS |
| 2020 | wait_blank_minus9 | flag | 1528 | REVIEW |
| 2020 | wait_exceeds_visit | flag | 0 | PASS |
| 2020 | wait_not_applicable_minus7 | flag | 358 | REVIEW |
| 2020 | zip_crc_error | error | 0 | PASS |
| 2021 | ADMITHOS_outside_binary_codes | error | 0 | PASS |
| 2021 | DIEDED_outside_binary_codes | error | 0 | PASS |
| 2021 | DOA_outside_binary_codes | error | 0 | PASS |
| 2021 | LBTC_outside_binary_codes | error | 0 | PASS |
| 2021 | LEFTAMA_outside_binary_codes | error | 0 | PASS |
| 2021 | LOV_unexpected_negative_code | error | 0 | PASS |
| 2021 | LWBS_outside_binary_codes | error | 0 | PASS |
| 2021 | NODISP_outside_binary_codes | error | 0 | PASS |
| 2021 | NOFU_outside_binary_codes | error | 0 | PASS |
| 2021 | OBSDIS_outside_binary_codes | error | 0 | PASS |
| 2021 | OBSHOS_outside_binary_codes | error | 0 | PASS |
| 2021 | OTHDISP_outside_binary_codes | error | 0 | PASS |
| 2021 | RETREFFU_outside_binary_codes | error | 0 | PASS |
| 2021 | RETRNED_outside_binary_codes | error | 0 | PASS |
| 2021 | TRANNH_outside_binary_codes | error | 0 | PASS |
| 2021 | TRANOTH_outside_binary_codes | error | 0 | PASS |
| 2021 | TRANPSYC_outside_binary_codes | error | 0 | PASS |
| 2021 | WAITTIME_unexpected_negative_code | error | 0 | PASS |
| 2021 | departure_flag_overlap | flag | 22 | REVIEW |
| 2021 | disposition_conflict | flag | 0 | PASS |
| 2021 | duplicate_visit_key | error | 0 | PASS |
| 2021 | invalid_visit_weight | error | 0 | PASS |
| 2021 | missing_required_variables | error | 0 | PASS |
| 2021 | missing_visit_key_component | error | 0 | PASS |
| 2021 | wait_blank_minus9 | flag | 1887 | REVIEW |
| 2021 | wait_exceeds_visit | flag | 0 | PASS |
| 2021 | wait_not_applicable_minus7 | flag | 450 | REVIEW |
| 2021 | zip_crc_error | error | 0 | PASS |
| 2022 | ADMITHOS_outside_binary_codes | error | 0 | PASS |
| 2022 | DIEDED_outside_binary_codes | error | 0 | PASS |
| 2022 | DOA_outside_binary_codes | error | 0 | PASS |
| 2022 | LBTC_outside_binary_codes | error | 0 | PASS |
| 2022 | LEFTAMA_outside_binary_codes | error | 0 | PASS |
| 2022 | LOV_unexpected_negative_code | error | 0 | PASS |
| 2022 | LWBS_outside_binary_codes | error | 0 | PASS |
| 2022 | NODISP_outside_binary_codes | error | 0 | PASS |
| 2022 | NOFU_outside_binary_codes | error | 0 | PASS |
| 2022 | OBSDIS_outside_binary_codes | error | 0 | PASS |
| 2022 | OBSHOS_outside_binary_codes | error | 0 | PASS |
| 2022 | OTHDISP_outside_binary_codes | error | 0 | PASS |
| 2022 | RETREFFU_outside_binary_codes | error | 0 | PASS |
| 2022 | RETRNED_outside_binary_codes | error | 0 | PASS |
| 2022 | TRANNH_outside_binary_codes | error | 0 | PASS |
| 2022 | TRANOTH_outside_binary_codes | error | 0 | PASS |
| 2022 | TRANPSYC_outside_binary_codes | error | 0 | PASS |
| 2022 | WAITTIME_unexpected_negative_code | error | 0 | PASS |
| 2022 | departure_flag_overlap | flag | 28 | REVIEW |
| 2022 | disposition_conflict | flag | 0 | PASS |
| 2022 | duplicate_visit_key | error | 0 | PASS |
| 2022 | invalid_visit_weight | error | 0 | PASS |
| 2022 | missing_required_variables | error | 0 | PASS |
| 2022 | missing_visit_key_component | error | 0 | PASS |
| 2022 | wait_blank_minus9 | flag | 2173 | REVIEW |
| 2022 | wait_exceeds_visit | flag | 0 | PASS |
| 2022 | wait_not_applicable_minus7 | flag | 580 | REVIEW |
| 2022 | zip_crc_error | error | 0 | PASS |