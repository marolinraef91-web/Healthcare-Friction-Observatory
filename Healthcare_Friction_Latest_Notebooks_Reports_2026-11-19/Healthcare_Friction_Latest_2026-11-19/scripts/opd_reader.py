"""Observed OPD extraction preserving source-row lineage and ambiguity flags."""
from pathlib import Path
import hashlib, json
import pandas as pd
import source_readers as readers

def opd_datetime(series):
    return pd.to_datetime(series,format='%m/%d/%Y %H:%M',errors='coerce')

def show(frame):
    print(frame.to_string(index=False))

def check(table,rule,mask,evaluated=None,severity='review',interpretation=''):
    readers.check('opd',rule,pd.Series(mask).fillna(False).astype(bool).sum(),
                  severity='data_error' if severity=='error' else 'flag')

def run():
    opd=pd.read_csv(readers.ROOT/'data/raw/opd/HospitalOPD-noname.csv',dtype='string',keep_default_na=False).apply(lambda s:s.str.strip().replace('',pd.NA))
    check('opd','exact_duplicate_rows',opd.duplicated())
    definitions=pd.read_csv(readers.ROOT/'data/metadata/opd_field_definitions.csv').set_index('column')
    profile=[]
    for col in opd:
        parsed=opd_datetime(opd[col]) if col.endswith('_datetime') else opd[col]
        invalid=opd[col].notna() & parsed.isna()
        profile.append({'field':col,'definition':definitions.loc[col,'description'],'dtype':str(parsed.dtype),'rows':len(opd),'missing':int(opd[col].isna().sum()),'unique':int(opd[col].nunique()),'invalid_nonempty':int(invalid.sum())})
        if col.endswith('_datetime'): check('opd',col+': parse',invalid,severity='error')
    pd.DataFrame(profile).to_csv(readers.REPORTS/'opd_raw_dictionary_and_profile.csv',index=False)
    OPD_KEY = 'opd.HospitalOPD-noname'
    for col in ['record_no', 'patient_id', 'appointment_id', 'appointment_start_datetime', 'prescription_order_id']:
        check(OPD_KEY, col + ': required_missing', opd[col].isna(), severity='error')
    check(OPD_KEY, 'record_no_duplicate', opd.record_no.duplicated(), severity='error')
    check(OPD_KEY, 'duplicate_business_row_excluding_record_no', opd.drop(columns='record_no').duplicated())
    appointment_people = opd.groupby('appointment_id').patient_id.nunique()
    check(OPD_KEY, 'appointment_multiple_patients', appointment_people > 1, severity='error')
    date_ranges = []
    for col in [c for c in opd if c.endswith('_datetime')]:
        parsed = opd_datetime(opd[col])
        date_ranges.append({'source': 'opd', 'field': col, 'valid_rows': int(parsed.notna().sum()),
                            'min': str(parsed.min()), 'max': str(parsed.max()), 'timezone': 'unspecified local'})
    for stage in ['prescription', 'lab', 'imaging', 'pharmacy']:
        start, end = [opd_datetime(opd[f'{stage}_{edge}_datetime']) for edge in ['start', 'end']]
        valid = start.notna() & end.notna()
        check(OPD_KEY, stage + ': end_before_start', valid & (end < start), valid.sum(), 'error')
        check(OPD_KEY, stage + ': start_before_appointment', start.notna() & (start < opd_datetime(opd.appointment_start_datetime)), start.notna().sum(), 'review', 'An association or date issue; do not interpret negative gaps as waiting.')

    # Construct stage records from the wide file without multiplying rows by joining its services.
    # A record variant is a distinct payload, not a claim that every variant is a separate service.
    stage_specs = {
     'appointment': ('appointment_id', 'appointment_start_datetime', None, None, None),
     'prescription': ('prescription_order_id', 'prescription_start_datetime', 'prescription_end_datetime', 'prescription_doctor_id', None),
     'lab': ('lab_id', 'lab_start_datetime', 'lab_end_datetime', None, 'lab_name'),
     'imaging': ('imaging_request_id', 'imaging_start_datetime', 'imaging_end_datetime', None, 'imaging_name'),
     'pharmacy': ('pharmacy_sale_line_id', 'pharmacy_start_datetime', 'pharmacy_end_datetime', None, 'medicine_name'),
    }
    opd_events, lineage_parts, stage_profiles = [], [], []
    for stage, (id_col, start_col, end_col, resource_col, label_col) in stage_specs.items():
        sub = opd.loc[opd[id_col].notna()].copy()
        payload = ['patient_id', id_col, start_col] + [c for c in [end_col, resource_col, label_col] if c]
        signatures = sub[payload].apply(lambda row: hashlib.sha256(json.dumps([None if pd.isna(x) else str(x) for x in row], separators=(',', ':')).encode()).hexdigest()[:24], axis=1)
        sub['_event_key'] = 'opd:' + stage + ':' + signatures
        links = pd.DataFrame({'event_key': sub['_event_key'], 'case_key': 'opd:' + sub.appointment_id,
                              'source_row': sub.record_no, 'source_activity': stage,
                              'source_natural_id': sub[id_col]})
        lineage_parts.append(links)
        natural_case_counts = sub.groupby(id_col).appointment_id.nunique()
        natural_variant_counts = sub.groupby(id_col)['_event_key'].nunique()
        unique = sub.drop_duplicates('_event_key').copy()
        event_case_counts = sub.groupby('_event_key').appointment_id.nunique()
        start = opd_datetime(unique[start_col])
        end = opd_datetime(unique[end_col]) if end_col else pd.Series(pd.NaT, index=unique.index)
        duration = (end - start).dt.total_seconds() / 60
        natural_ambiguous = unique[id_col].map(natural_case_counts) > 1
        variant_conflict = unique[id_col].map(natural_variant_counts) > 1
        precedes_appointment = (start < opd_datetime(unique.appointment_start_datetime)).fillna(False)
        duration_valid = start.notna() & end.notna() & (duration >= 0)
        frame = pd.DataFrame({
            'source_system': 'opd', 'source_nature': 'publisher_reported_anonymized_observational',
            'event_key': unique['_event_key'],
            'case_key': ('opd:' + unique.appointment_id).mask(natural_ambiguous),
            'patient_key': 'opd:' + unique.patient_id, 'activity': stage,
            'source_natural_id': unique[id_col], 'source_row': unique.record_no,
            'start_raw': unique[start_col], 'end_raw': unique[end_col] if end_col else pd.NA,
            'start_time': start.astype('string'), 'end_time': end.astype('string'),
            'clock_basis': 'local_timezone_unspecified', 'elapsed_minutes': duration.where(duration_valid),
            'duration_valid': duration_valid, 'ambiguous_visit_link': natural_ambiguous,
            'multiple_payload_variants': variant_conflict,
            'precedes_linked_appointment': precedes_appointment,
            'eligible_interval_summary': duration_valid & ~natural_ambiguous & ~variant_conflict & ~precedes_appointment,
            'resource_key': ('opd:provider:' + unique[resource_col]) if resource_col else pd.NA,
            'source_label': unique[label_col] if label_col else pd.NA,
            'metric_semantics': 'appointment_anchor' if stage == 'appointment' else 'recorded_interval_not_verified_queue_wait',
        })
        opd_events.append(frame)
        stage_profiles.append({'stage': stage, 'source_rows': len(sub), 'natural_ids': sub[id_col].nunique(),
                               'record_variants': len(unique), 'ids_linked_to_multiple_visits': int((natural_case_counts > 1).sum()),
                               'ids_with_multiple_payloads': int((natural_variant_counts > 1).sum()),
                               'eligible_nonnegative_intervals': int(frame.eligible_interval_summary.sum())})
        check(OPD_KEY, stage + ': natural_id_multiple_visits', natural_case_counts > 1,
              interpretation='Retain associations in lineage; do not assign these records to a single visit.')
        check(OPD_KEY, stage + ': natural_id_multiple_payloads', natural_variant_counts > 1,
              interpretation='Keep variants. Excluded from default interval summaries until source grain is resolved.')
    opd_events = pd.concat(opd_events, ignore_index=True)
    lineage = pd.concat(lineage_parts, ignore_index=True)
    stage_profiles = pd.DataFrame(stage_profiles)
    visits = opd[['appointment_id', 'patient_id', 'appointment_start_datetime']].drop_duplicates().copy()
    assert visits.appointment_id.is_unique
    visits['case_key'], visits['patient_key'] = 'opd:' + visits.appointment_id, 'opd:' + visits.patient_id
    visits['source_system'] = 'opd'
    visit_flow_codes = opd.groupby('appointment_id').flow_code.agg(lambda x: ','.join(sorted(x.dropna().unique())))
    visits['recorded_flow_codes'] = visits.appointment_id.map(visit_flow_codes)
    print('Distinct source record variants, not new synthetic observations:')
    show(stage_profiles)


    readers.check('opd','duplicate_prepared_event_key',opd_events.event_key.duplicated().sum(),'error')
    readers.save(opd_events,'opd_events.csv.gz')
    readers.save(visits,'opd_visits.csv.gz')
    readers.save(lineage,'opd_event_lineage.csv.gz')
    stage_profiles.to_csv(readers.REPORTS/'opd_stage_grain_audit.csv',index=False)
    pd.DataFrame(date_ranges).to_csv(readers.REPORTS/'opd_date_ranges.csv',index=False)
    eligible=opd_events[opd_events.eligible_interval_summary]
    eligible.groupby('activity').elapsed_minutes.agg(eligible_records='size',median_minutes='median',mean_minutes='mean').reset_index().to_csv(readers.REPORTS/'opd_interval_summary.csv',index=False)
    coverage=[]
    for stage,(id_col,*_) in stage_specs.items():
        n=opd.loc[opd[id_col].notna(),'appointment_id'].nunique()
        coverage.append({'stage':stage,'recorded_appointments':n,'all_appointments':len(visits),'recorded_pct':100*n/len(visits)})
    pd.DataFrame(coverage).to_csv(readers.REPORTS/'opd_recorded_service_coverage.csv',index=False)
    summary={'source_rows':len(opd),'patients':int(opd.patient_id.nunique()),'appointments':len(visits),'record_variants':len(opd_events),'lineage_associations':len(lineage)}
    (readers.REPORTS/'opd_summary.json').write_text(json.dumps(summary,indent=2))
    return visits,opd_events
