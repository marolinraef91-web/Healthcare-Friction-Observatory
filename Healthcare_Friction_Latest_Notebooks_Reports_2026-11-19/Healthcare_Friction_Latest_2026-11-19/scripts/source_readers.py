"""Observed-source readers refreshed 2026-11-19. Reproducible Step 1 exploration. Raw inputs are never modified.

Run from the extracted latest package with Python 3.12 and requirements.txt.
This is exploratory preparation, not a production ETL or a staffing forecast.
"""
from pathlib import Path
import collections
import hashlib
import io
import json
import re
import sys
import time
import zipfile
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.deps'))
import yaml

OUT = ROOT / 'data/exploration'
REPORTS = ROOT / 'reports'
for folder in [OUT, REPORTS]:
    folder.mkdir(parents=True, exist_ok=True)
CHECKS = []


def check(source, rule, affected, severity='flag'):
    CHECKS.append(dict(source=source, rule=rule, affected=int(affected), severity=severity))
    if severity == 'error' and affected:
        raise ValueError(f'{source}: {rule}: {affected}')


def save(frame, name):
    frame.to_csv(OUT / name, index=False, compression={'method': 'gzip', 'mtime': 0})


def nhamcs():
    """Keep official numeric codes; derive explicitly nullable analytical fields."""
    disposition = 'NODISP LWBS LBTC LEFTAMA NOFU RETRNED RETREFFU DOA DIEDED TRANNH TRANPSYC TRANOTH ADMITHOS OBSHOS OBSDIS OTHDISP'.split()
    fields = 'VMONTH VDAYR ARRTIME WAITTIME LOV AGE SEX IMMEDR ATTPHYS NURSEPR PHYSASST PATWT CSTRATM CPSUM PATCODE HOSPCODE'.split() + disposition
    frames, dictionaries, summaries, profiles = [], [], [], []
    for year in range(2019, 2023):
        path = next((ROOT / f'data/raw/nhamcs/{year}').glob('*.zip'))
        with zipfile.ZipFile(path) as archive:
            check(str(year), 'zip_crc_error', archive.testzip() is not None, 'error')
            member = next(n for n in archive.namelist() if n.lower().endswith('.dta'))
            data = archive.read(member)
        with pd.io.stata.StataReader(io.BytesIO(data)) as reader:
            labels, values = reader.variable_labels(), reader.value_labels()
        values = {name: {str(k): v for k, v in mapping.items()} for name, mapping in values.items()}
        (ROOT / f'data/metadata/nhamcs_{year}_value_labels.json').write_text(json.dumps(values, indent=2, default=str), encoding='utf-8')
        check(str(year), 'missing_required_variables', len(set(fields) - set(labels)), 'error')
        # Profile all source variables, year by year; retain only operational fields.
        raw = pd.read_stata(io.BytesIO(data), convert_categoricals=False)
        for col in raw:
            series = raw[col]
            numeric = pd.api.types.is_numeric_dtype(series)
            profiles.append(dict(year=year, field=col, dtype=str(series.dtype), rows=len(raw), missing=int(series.isna().sum()), unique=int(series.nunique(dropna=True)),
                                 negative_values=int((series < 0).sum()) if numeric else None))
            dictionaries.append(dict(year=year, field=col, definition=labels.get(col, ''), selected_for_operations=col in fields,
                                     dtype=str(series.dtype), codebook=f'data/raw/nhamcs/{year}/documentation.pdf'))
        d = raw[fields].copy()
        del raw
        d.insert(0, 'survey_year', year)
        d['source_system'] = 'nhamcs'
        d['source_nature'] = 'observed_sampled_ed_visits'
        d['case_key'] = 'nhamcs:' + str(year) + ':' + d.HOSPCODE.astype('Int64').astype(str) + ':' + d.PATCODE.astype('Int64').astype(str)
        check(str(year), 'duplicate_visit_key', d.case_key.duplicated().sum(), 'error')
        check(str(year), 'missing_visit_key_component', d[['HOSPCODE', 'PATCODE']].isna().any(axis=1).sum(), 'error')
        check(str(year), 'invalid_visit_weight', ((d.PATWT <= 0) | d.PATWT.isna()).sum(), 'error')
        for col in disposition:
            check(str(year), f'{col}_outside_binary_codes', (~d[col].isin([0, 1])).sum(), 'error')
        for col in ['WAITTIME', 'LOV']:
            check(str(year), f'{col}_unexpected_negative_code', ((d[col] < 0) & ~d[col].isin([-7, -9])).sum(), 'error')
        d['wait_minutes_reported'] = d.WAITTIME.where(d.WAITTIME >= 0).astype('Float64')
        d['visit_minutes_reported'] = d.LOV.where(d.LOV >= 0).astype('Float64')
        d['wait_exceeds_visit'] = (d.wait_minutes_reported > d.visit_minutes_reported).fillna(False)
        d['wait_eligible'] = d.wait_minutes_reported.notna() & ~d.wait_exceeds_visit
        d['wait_minutes_eligible'] = d.wait_minutes_reported.where(d.wait_eligible)
        flags = d[['LWBS', 'LBTC', 'LEFTAMA']].eq(1)
        d['any_early_departure_recorded'] = flags.any(axis=1)
        d['departure_flag_overlap'] = flags.sum(axis=1) > 1
        d['disposition_conflict'] = d.NODISP.eq(1) & d[disposition[1:]].eq(1).any(axis=1)
        d['outcome_status'] = np.select([d.disposition_conflict, d.NODISP.eq(1), d.any_early_departure_recorded],
            ['conflicting_disposition', 'unknown_disposition', 'early_departure_recorded'], default='no_early_departure_recorded')
        for flag in ['wait_exceeds_visit', 'departure_flag_overlap', 'disposition_conflict']:
            check(str(year), flag, d[flag].sum())
        check(str(year), 'wait_blank_minus9', d.WAITTIME.eq(-9).sum())
        check(str(year), 'wait_not_applicable_minus7', d.WAITTIME.eq(-7).sum())
        eligible = d.wait_minutes_eligible.dropna()
        summaries.append(dict(year=year, sampled_visits=len(d), lwbs=int(d.LWBS.sum()), lbtc=int(d.LBTC.sum()), leftama=int(d.LEFTAMA.sum()),
            distinct_early_departure=int(d.any_early_departure_recorded.sum()), overlapping_departure_flags=int(d.departure_flag_overlap.sum()),
            missing_disposition=int(d.NODISP.sum()), disposition_conflicts=int(d.disposition_conflict.sum()),
            eligible_waits=len(eligible), wait_exceeds_visit=int(d.wait_exceeds_visit.sum()),
            median_provider_wait_minutes=float(eligible.median()), p95_provider_wait_minutes=float(eligible.quantile(.95))))
        frames.append(d)
        print(f'NHAMCS {year}: {len(d):,} visits', flush=True)
    combined = pd.concat(frames, ignore_index=True)
    save(combined, 'nhamcs_visits.csv.gz')
    pd.DataFrame(dictionaries).to_csv(REPORTS / 'nhamcs_raw_dictionary.csv', index=False)
    pd.DataFrame(profiles).to_csv(REPORTS / 'nhamcs_raw_profile.csv', index=False)
    pd.DataFrame(summaries).to_csv(REPORTS / 'nhamcs_annual_summary.csv', index=False)
    return combined


def pcr():
    """Parse all YAML documents safely, with source-file/document lineage."""
    path = ROOT / 'data/raw/pcr/PCR_Lab_Data.zip'
    check('pcr', 'publisher_md5_mismatch', hashlib.md5(path.read_bytes()).hexdigest() != 'ef6cba2876c15797f5540843ce96aea8', 'error')
    events, traces, hierarchy = [], [], []
    key_counts = collections.Counter()
    with zipfile.ZipFile(path) as archive:
        check('pcr', 'zip_crc_error', archive.testzip() is not None, 'error')
        stack = {}
        for line_no, line in enumerate(archive.read('PCR_Lab_Data/index.txt').decode('utf-8').splitlines(), 1):
            match = re.fullmatch(r'(\s*)(.*?) \(([0-9a-f-]{36})\) - (\d+)\s*', line)
            if not match:
                check('pcr', f'unparsed_index_line_{line_no}', 1, 'error')
            indent, name, uuid, instance = match.groups()
            level = len(indent) // 2
            parent = stack.get(level - 1, '') if level else ''
            kind = 'sample' if name.startswith('Sample:') else 'wellplate' if name.startswith('Wellplate:') else 'controller'
            hierarchy.append(dict(process_key='pcr:' + uuid, process_uuid=uuid, parent_process_key='pcr:' + parent if parent else '',
                                  process_kind=kind, index_name=name, index_instance_id=instance, index_line=line_no))
            stack[level] = uuid
            for k in list(stack):
                if k > level: del stack[k]
        members = [n for n in archive.namelist() if n.startswith('PCR_Lab_Data/') and n.endswith('.xes.yaml')]
        for number, name in enumerate(members, 1):
            uuid = Path(name).name.removesuffix('.xes.yaml')
            trace = None
            for doc_no, document in enumerate(yaml.load_all(archive.read(name), Loader=yaml.CSafeLoader), 1):
                if not document: continue
                if 'log' in document:
                    trace = document['log']['trace']
                    traces.append(dict(process_key='pcr:' + uuid, process_uuid=uuid, trace_name=str(trace.get('cpee:name', '')),
                                       trace_instance=str(trace.get('concept:name', '')), source_file=name))
                    check('pcr', 'trace_uuid_filename_mismatch', trace.get('cpee:instance') != uuid, 'error')
                elif 'event' in document:
                    e = document['event']
                    key_counts.update(e.keys())
                    events.append(dict(event_key=f'pcr:{uuid}:{doc_no}', process_key='pcr:' + uuid, source_document=doc_no,
                        activity=str(e.get('concept:name', '')), activity_id=str(e.get('cpee:activity', '')),
                        activity_instance=str(e.get('cpee:activity_uuid', '')), lifecycle=str(e.get('lifecycle:transition', '')),
                        engine_transition=str(e.get('cpee:lifecycle:transition', '')), process_state=str(e.get('cpee:state', '')),
                        timestamp_raw=str(e.get('time:timestamp', '')), instance_consistent=e.get('cpee:instance') == uuid))
                else:
                    check('pcr', f'unexpected_document_{name}_{doc_no}', 1, 'error')
            check('pcr', 'missing_log_header', trace is None, 'error')
            if number % 1000 == 0: print(f'PCR: {number:,}/{len(members):,} logs parsed', flush=True)
    h = pd.DataFrame(hierarchy)
    t = pd.DataFrame(traces)
    check('pcr', 'duplicate_hierarchy_uuid', h.process_key.duplicated().sum(), 'error')
    check('pcr', 'duplicate_trace_uuid', t.process_key.duplicated().sum(), 'error')
    check('pcr', 'index_without_trace', (~h.process_key.isin(t.process_key)).sum())
    t = t.merge(h.drop(columns='process_uuid'), on='process_key', how='left', validate='one_to_one', indicator=True)
    check('pcr', 'trace_without_index', t._merge.ne('both').sum())
    t = t.drop(columns='_merge')
    e = pd.DataFrame(events)
    e['timestamp_utc'] = pd.to_datetime(e.timestamp_raw, errors='coerce', utc=True, format='mixed')
    check('pcr', 'unparseable_event_timestamp', e.timestamp_utc.isna().sum())
    check('pcr', 'event_instance_mismatch', (~e.instance_consistent).sum(), 'error')
    check('pcr', 'duplicate_event_key', e.event_key.duplicated().sum(), 'error')
    check('pcr', 'duplicate_operational_payload', e.duplicated(['process_key','activity_instance','lifecycle','engine_transition','process_state','timestamp_raw']).sum())
    check('pcr', 'out_of_timestamp_order_adjacent', e.groupby('process_key', sort=False).timestamp_utc.diff().lt(pd.Timedelta(0)).sum())
    # Only unique start/complete activity-instance pairs may become durations.
    life = e[e.lifecycle.isin(['start', 'complete']) & e.activity_instance.ne('')].copy()
    groups = life.groupby(['process_key','activity_instance'], sort=False)
    counts = groups.lifecycle.value_counts().unstack(fill_value=0)
    valid_keys = counts[(counts.get('start', 0) == 1) & (counts.get('complete', 0) == 1)].reset_index()[['process_key','activity_instance']]
    check('pcr', 'activity_instances_without_unique_start_complete_pair', len(counts) - len(valid_keys))
    check('pcr', 'lifecycle_rows_without_activity_instance', (e.lifecycle.isin(['start','complete']) & e.activity_instance.eq('')).sum())
    paired = life.merge(valid_keys, on=['process_key','activity_instance'], validate='many_to_one')
    starts = paired[paired.lifecycle.eq('start')][['process_key','activity_instance','event_key','activity','timestamp_utc']].rename(columns={'event_key':'start_event_key','timestamp_utc':'start_time'})
    ends = paired[paired.lifecycle.eq('complete')][['process_key','activity_instance','event_key','activity','timestamp_utc']].rename(columns={'event_key':'end_event_key','timestamp_utc':'end_time','activity':'end_activity'})
    intervals = starts.merge(ends, on=['process_key','activity_instance'], validate='one_to_one')
    intervals['elapsed_minutes'] = (intervals.end_time - intervals.start_time).dt.total_seconds() / 60
    intervals['duration_valid'] = intervals.elapsed_minutes.ge(0) & intervals.activity.eq(intervals.end_activity)
    intervals['explicit_wait_activity'] = intervals.activity.str.startswith('Wait for ')
    intervals['metric_semantics'] = np.where(intervals.explicit_wait_activity, 'workflow_wait_elapsed_not_patient_queue', 'workflow_activity_elapsed_not_staff_busy_time')
    check('pcr', 'invalid_paired_duration', (~intervals.duration_valid).sum())
    intervals = intervals.merge(t[['process_key','process_kind','parent_process_key']], on='process_key', validate='many_to_one')
    # Last logged engine state is descriptive, never interpreted as patient dropout.
    last = e[e.process_state.ne('')].sort_values(['timestamp_utc','source_document']).groupby('process_key').tail(1)
    t = t.merge(last[['process_key','process_state']].rename(columns={'process_state':'last_recorded_engine_state'}), on='process_key', how='left', validate='one_to_one')
    span = e.groupby('process_key').timestamp_utc.agg(first_event_utc='min',last_event_utc='max')
    t = t.merge(span, on='process_key', validate='one_to_one')
    save(e, 'pcr_events.csv.gz')
    save(t, 'pcr_processes.csv.gz')
    save(intervals, 'pcr_activity_intervals.csv.gz')
    counts.reset_index().to_csv(REPORTS / 'pcr_pairing_audit.csv.gz', index=False, compression={'method':'gzip','mtime':0})
    pd.DataFrame([{'raw_event_field':k,'present_documents':v} for k,v in key_counts.items()]).to_csv(REPORTS / 'pcr_raw_field_presence.csv', index=False)
    eligible = intervals[intervals.duration_valid]
    summary = eligible.groupby(['process_kind','activity','metric_semantics']).elapsed_minutes.agg(paired_activities='size', median_minutes='median',mean_minutes='mean',p95_minutes=lambda s:s.quantile(.95),max_minutes='max').reset_index()
    summary.to_csv(REPORTS / 'pcr_activity_summary.csv', index=False)
    info = dict(process_logs=len(t), index_rows=len(h), event_documents=len(e), paired_intervals=len(intervals), eligible_intervals=int(intervals.duration_valid.sum()),
                process_kind_counts=t.process_kind.value_counts(dropna=False).to_dict(), first_timestamp=str(e.timestamp_utc.min()), last_timestamp=str(e.timestamp_utc.max()))
    (REPORTS / 'pcr_summary.json').write_text(json.dumps(info, indent=2), encoding='utf-8')
    print(json.dumps(info), flush=True)
    return t, intervals

