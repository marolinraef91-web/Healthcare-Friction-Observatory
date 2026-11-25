# PCR laboratory quality report

Snapshot: 2026-11-19. Publisher-reported real anonymized laboratory workflow logs, not patient visit records. The published MD5 matches the original ZIP.

6,339 process logs contain 317,905 event documents; 50,309 start/complete pairs qualify as activity intervals. The hierarchy contains 6,166 sample processes, 165 plate processes and 8 controllers. UUID joins preserve the index hierarchy.

Actual timestamps span 2023-04-02 15:59:59.568000+00:00 to 2023-06-14 07:25:03.527000+00:00. This is narrower than the publisher's advertised collection period. Timestamps are normalized using their explicit offsets; file order is not assumed chronological.

Only one start and one completion for the same process/activity UUID can form a duration, with matching labels and a nonnegative interval. Unmatched activity instances and events lacking invocation UUIDs remain in raw/prepared events and the pairing audit. Repeated projected payloads are retained because omitted nested payloads may differ. Engine state abandoned is not patient dropout. Shared plate waits cannot be summed into independent plate workload.

| process_kind | activity | paired_activities | median_minutes | p95_minutes |
| --- | --- | --- | --- | --- |
| sample | Wait for plate validation | 6081 | 165.113 | 496.255 |
| wellplate | Import EPS File | 164 | 154.996 | 508.823 |
| wellplate | Validate plate | 163 | 4.125 | 12.543 |

These are workflow elapsed intervals, not verified staff busy time or machine processing time. Delays do not prove their cause. Raw nested descriptions/payloads remain in the ZIP and are never executed.

[Publisher record](https://zenodo.org/records/11617408).

## Fresh validation checks

| source | rule | severity | affected | status |
| --- | --- | --- | --- | --- |
| pcr | activity_instances_without_unique_start_complete_pair | flag | 33481 | REVIEW |
| pcr | duplicate_event_key | error | 0 | PASS |
| pcr | duplicate_hierarchy_uuid | error | 0 | PASS |
| pcr | duplicate_operational_payload | flag | 197 | REVIEW |
| pcr | duplicate_trace_uuid | error | 0 | PASS |
| pcr | event_instance_mismatch | error | 0 | PASS |
| pcr | index_without_trace | flag | 0 | PASS |
| pcr | invalid_paired_duration | flag | 0 | PASS |
| pcr | lifecycle_rows_without_activity_instance | flag | 13344 | REVIEW |
| pcr | missing_log_header | error | 0 | PASS |
| pcr | out_of_timestamp_order_adjacent | flag | 50264 | REVIEW |
| pcr | publisher_md5_mismatch | error | 0 | PASS |
| pcr | trace_uuid_filename_mismatch | error | 0 | PASS |
| pcr | trace_without_index | flag | 0 | PASS |
| pcr | unparseable_event_timestamp | flag | 0 | PASS |
| pcr | zip_crc_error | error | 0 | PASS |