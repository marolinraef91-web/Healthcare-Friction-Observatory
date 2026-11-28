"""Current observed-data exploration and reports, snapshot 2026-11-19."""
from pathlib import Path
import hashlib
import io
import json
import sys
import zipfile
from datetime import datetime, timezone
import pandas as pd
import numpy as np
import source_readers as sr

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports'
SNAPSHOT='2026-11-19'


def read(name, **kwargs):
    return pd.read_csv(ROOT/'data/exploration'/name,keep_default_na=False,na_values=[''],**kwargs)


def verify_sources():
    manifest=json.loads((ROOT/'data/metadata/source_manifest.json').read_text())
    assert {r['source'] for r in manifest}=={'nhamcs','pcr','opd','mimic_demo'}
    result=[]
    for row in manifest:
        p=ROOT/row['path']; blob=p.read_bytes()
        assert hashlib.sha256(blob).hexdigest()==row['sha256'],p
        if row.get('published_md5'): assert hashlib.md5(blob).hexdigest()==row['published_md5']
        result.append({'source':row['source'],'path':row['path'],'bytes':len(blob),'hash_matched':True})
    (OUT/'source_verification.json').write_text(json.dumps(result,indent=2))
    print(f'{len(result)} raw files verified; four observed sources; no synthetic source.')
    return result


def mimic():
    raw=pd.read_csv(ROOT/'data/raw/mimic_demo/edstays.csv.gz',dtype={'subject_id':'string','hadm_id':'string','stay_id':'string'})
    required={'subject_id','hadm_id','stay_id','intime','outtime','gender','race','arrival_transport','disposition'}
    sr.check('mimic_demo','missing_expected_fields',len(required-set(raw)),'error')
    sr.check('mimic_demo','duplicate_stay_id',raw.stay_id.duplicated().sum(),'error')
    sr.check('mimic_demo','missing_stay_or_patient_id',raw[['stay_id','subject_id']].isna().any(axis=1).sum(),'error')
    sr.check('mimic_demo','exact_duplicate_rows',raw.duplicated().sum(),'error')
    start=pd.to_datetime(raw.intime,errors='coerce'); end=pd.to_datetime(raw.outtime,errors='coerce')
    sr.check('mimic_demo','invalid_entry_exit_timestamp',(start.isna()|end.isna()).sum(),'error')
    elapsed=(end-start).dt.total_seconds()/60
    sr.check('mimic_demo','negative_ed_stay',(elapsed<0).sum(),'error')
    sr.check('mimic_demo','missing_hospital_admission_link',raw.hadm_id.isna().sum())
    d=raw.copy()
    d['source_system']='mimic_demo';d['source_nature']='real_deidentified_demo_subset'
    d['case_key']='mimic_demo:2.2:'+d.stay_id
    d['patient_key']='mimic_demo:2.2:'+d.subject_id
    d['total_ed_stay_minutes']=elapsed
    d['early_departure_recorded']=d.disposition.isin(['LEFT WITHOUT BEING SEEN','LEFT AGAINST MEDICAL ADVICE','ELOPED'])
    d['metric_semantics']='total_ed_stay_not_doctor_wait'
    sr.save(d,'mimic_demo_visits.csv.gz')
    raw.disposition.value_counts(dropna=False).rename_axis('disposition').reset_index(name='visits').to_csv(OUT/'mimic_disposition_counts.csv',index=False)
    definitions={
        'subject_id':'De-identified patient identifier within MIMIC; not linkable to other sources.',
        'hadm_id':'Linked hospital admission identifier if present; missing is not dropout.',
        'stay_id':'Unique ED stay identifier.', 'intime':'ED entry timestamp with MIMIC de-identification date shifts.',
        'outtime':'ED exit timestamp, not doctor service completion.', 'gender':'Source gender category.',
        'race':'Source race category.', 'arrival_transport':'Recorded transport category.',
        'disposition':'Source ED departure disposition; preserve explicit categories.'}
    pd.DataFrame([{'field':c,'definition':definitions[c],'dtype':str(raw[c].dtype),'rows':len(raw),'missing':int(raw[c].isna().sum()),'unique':int(raw[c].nunique())} for c in raw]).to_csv(OUT/'mimic_raw_dictionary_and_profile.csv',index=False)
    result={'source':'MIMIC-IV-ED Demo v2.2','visits':len(d),'patients':int(d.subject_id.nunique()),
            'early_departure_visits':int(d.early_departure_recorded.sum()),'median_total_ed_stay_minutes':float(elapsed.median()),
            'missing_admission_link':int(raw.hadm_id.isna().sum()),'published_demo_checksum_matches':True,'full_mimic_available':False}
    (OUT/'mimic_summary.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    return d


def table(frame):
    def fmt(x):
        if pd.isna(x): return ''
        return (f'{x:,.3f}' if isinstance(x,float) else str(x)).replace('|','/').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(frame.columns)+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+['| '+' | '.join(fmt(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None)])


def write_report(name, text):
    import markdown
    (OUT/(name+'.md')).write_text(text,encoding='utf-8')
    body=markdown.markdown(text,extensions=['tables','fenced_code'])
    page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Healthcare Friction quality report</title><style>body{font:16px/1.6 system-ui,sans-serif;color:#203344;max-width:1180px;margin:40px auto;padding:0 24px}h1{font-size:29px}h2{color:#086972;margin-top:32px}table{border-collapse:collapse;width:100%;font-size:13px;display:block;overflow-x:auto}th,td{padding:9px;border:1px solid #ced8df;text-align:left;vertical-align:top}th{background:#edf4f6}code{overflow-wrap:anywhere;background:#f0f3f5}a{color:#075ba1}@media print{body{font-size:11px}table{font-size:9px}tr{break-inside:avoid}}</style></head><body>'+body+'</body></html>'
    (OUT/(name+'.html')).write_text(page,encoding='utf-8')


def finalize():
    checks=pd.DataFrame(sr.CHECKS).groupby(['source','rule','severity'],as_index=False).affected.sum()
    checks['status']=np.where(checks.affected.eq(0),'PASS','REVIEW')
    checks.to_csv(OUT/'validation_results.csv',index=False)
    definitions=json.loads((ROOT/'data/metadata/prepared_field_definitions.json').read_text())
    opd_def=pd.read_csv(OUT/'opd_raw_dictionary_and_profile.csv').set_index('field').definition.to_dict()
    nh_def=pd.read_csv(OUT/'nhamcs_raw_dictionary.csv').drop_duplicates('field').set_index('field').definition.to_dict()
    mi_def=pd.read_csv(OUT/'mimic_raw_dictionary_and_profile.csv').set_index('field').definition.to_dict()
    definitions.update(opd_def);definitions.update(nh_def);definitions.update(mi_def)
    definitions.update({
        'source_system':'Independent observed source: nhamcs, pcr, opd or mimic_demo.',
        'source_nature':'Observed survey, publisher-reported observational log or real de-identified demo.',
        'case_key':'Source-qualified visit identifier; never join across independent populations.',
        'patient_key':'Patient ID qualified by source; no cross-source patient match.',
        'total_ed_stay_minutes':'ED exit minus entry in minutes; includes care, not specifically waiting.',
        'early_departure_recorded':'MIMIC disposition is LWBS, LEFT AGAINST MEDICAL ADVICE or ELOPED. Not a longitudinal treatment-completion label.',
        'source_row':'Original OPD record_no for lineage.', 'source_activity':'OPD stage label for this source-row association.',
        'source_natural_id':'Native OPD service/appointment identifier; may have multiple visit associations or payload variants.',
        'recorded_flow_codes':'Distinct source flow_code values associated with the appointment; not an intended-care-plan definition.',
        'clock_basis':'OPD local timezone unspecified; PCR retains original offset and normalizes timestamps to UTC.',
        'start_raw':'Original unmodified timestamp text.', 'end_raw':'Original unmodified timestamp text, absent for appointment anchors.',
        'ambiguous_visit_link':'Native OPD service ID links to multiple appointments; prepared case_key is left null.',
        'multiple_payload_variants':'OPD natural ID has more than one distinct patient/timestamp/resource/label payload.',
        'precedes_linked_appointment':'Parsed OPD stage start precedes its retained source appointment anchor.',
        'eligible_interval_summary':'OPD interval nonnegative, unambiguous, single payload and not before its appointment anchor.',
        'resource_key':'Source-qualified OPD prescriber/account ID; not evidence of staffed capacity.',
        'source_label':'Source test, imaging or medication label.',
        'metric_semantics':'Defines the metric scope; elapsed workflow/recorded intervals and total stays are not interchangeable queue waits.'})
    profiles=[];inventory=[]
    for path in sorted((ROOT/'data/exploration').glob('*.csv.gz')):
        d=read(path.name,low_memory=False)
        inventory.append({'file':path.name,'rows':len(d),'columns':len(d.columns),'compressed_mib':path.stat().st_size/2**20})
        for col in d:
            assert col in definitions, f'Missing field definition: {path.name}.{col}'
            profiles.append({'table':path.name,'field':col,'dtype':str(d[col].dtype),'missing':int(d[col].isna().sum()),'unique':int(d[col].nunique()),'definition':definitions[col]})
    pd.DataFrame(profiles).to_csv(OUT/'prepared_data_dictionary_and_profile.csv',index=False)
    used_fields={row['field'] for row in profiles}
    (ROOT/'data/metadata/prepared_field_definitions.json').write_text(json.dumps({key:definitions[key] for key in sorted(used_fields)},indent=2),encoding='utf-8')
    inventory=pd.DataFrame(inventory);inventory.to_csv(OUT/'table_inventory.csv',index=False)
    annual=pd.read_csv(OUT/'nhamcs_annual_summary.csv')
    pcr=json.loads((OUT/'pcr_summary.json').read_text())
    opd=json.loads((OUT/'opd_summary.json').read_text())
    mi=json.loads((OUT/'mimic_summary.json').read_text())
    coverage=pd.DataFrame([
        ['1. Wait before seeing a doctor','PARTIAL','CDC reports first physician/APRN/PA contact; no verified doctor-only timestamp.'],
        ['2. Department with longest queue wait','NOT ESTABLISHED','No comparable linked department queue measurements for one real hospital.'],
        ['3. Laboratory bottleneck','PARTIAL','Observed named workflow delays; no evidence establishing staffing/equipment cause.'],
        ['4. Patients not completing treatment','SUPPORTED WITH LIMITED SCOPE','Explicit ED early departures in CDC and MIMIC demo; not a full hospital treatment funnel or later adherence.'],
        ['5. Enough staff/equipment','NOT ESTABLISHED','Missing linked real rosters/capacity and an agreed service target.'],
        ['6. Adding staff/equipment','NOT ESTABLISHED','No observed intervention or validated model based on adequate real inputs.']
    ],columns=['question','status','evidence_limit'])
    coverage.to_csv(OUT/'question_coverage.csv',index=False)
    catalog=pd.DataFrame([
        ['nhamcs','CDC NHAMCS ED 2019-2022','observed_sampled_ed_visits',int(annual.sampled_visits.sum()),'sampled ED visits','https://www.cdc.gov/nchs/nhamcs/documentation/index.html'],
        ['pcr','PCR Lab Data','publisher_reported_anonymized_observational',pcr['event_documents'],'event documents','https://zenodo.org/records/11617408'],
        ['opd','HospitalOPD v1','publisher_reported_anonymized_observational',opd['source_rows'],'wide source rows','https://data.mendeley.com/datasets/j2hd2239dr/1'],
        ['mimic_demo','MIMIC-IV-ED Demo v2.2','real_deidentified_demo_subset',mi['visits'],'ED visits','https://physionet.org/content/mimic-iv-ed-demo/2.2/']
    ],columns=['source','name','nature','source_rows','row_unit','url'])
    catalog.to_csv(OUT/'source_catalog.csv',index=False)
    summary={'snapshot_date':SNAPSHOT,'source_count':4,'sources':catalog.source.tolist(),'synthetic_sources_included':False,'full_mimic_available':False,
             'nhamcs_visits':int(annual.sampled_visits.sum()),'nhamcs_early_departure_union':int(annual.distinct_early_departure.sum()),
             'nhamcs_lbtc':int(annual.lbtc.sum()),'pcr_event_documents':pcr['event_documents'],'pcr_paired_intervals':pcr['paired_intervals'],
             'opd_appointments':opd['appointments'],'mimic_demo_visits':mi['visits'],'validation_rules':len(checks),
             'hard_integrity_failures':int(checks.loc[checks.severity.eq('error'),'affected'].sum()),
             'data_quality_rules_flagging_records':int(((checks.affected>0)&checks.severity.ne('error')).sum()),
             'all_six_questions_fully_answerable':False,'generated_at_utc':datetime.now(timezone.utc).isoformat()}
    (OUT/'run_summary.json').write_text(json.dumps(summary,indent=2))
    scoped={'nhamcs':checks[checks.source.isin(['2019','2020','2021','2022'])],
            'pcr':checks[checks.source.eq('pcr')],'opd':checks[checks.source.eq('opd')],'mimic_demo':checks[checks.source.eq('mimic_demo')]}
    notes={
        'nhamcs':f'''# CDC NHAMCS quality report\n\nSnapshot: {SNAPSHOT}. Official observed ED survey data for 2019–2022, not a census. Four years are one source.\n\n{table(annual)}\n\nWAITTIME refers to first physician/APRN/PA contact, not doctor-only. Raw -9 (blank) and -7 (not seen by these providers) remain preserved; derived waits are null. Waits exceeding known visit length are flagged and excluded. Disposition fields are checkboxes and may overlap. NODISP identifies an unanswered disposition item.\n\nThe distinct early-departure union is {summary['nhamcs_early_departure_union']:,} sampled visits; {summary['nhamcs_lbtc']:,} explicitly record leaving before treatment completion. Results here are unweighted sample descriptions. PATWT, CSTRATM and CPSUM are retained; population estimates need the survey design and reliability rules. Hospital IDs are not assumed stable across years. No first-provider timestamps were fabricated from month/day-of-week fields.\n\nAll original variables were reprofiled in nhamcs_raw_profile.csv, with official labels in nhamcs_raw_dictionary.csv and year-specific value-label JSON/codebooks in data/. Negative-code counts in the raw profile need field-specific interpretation.\n\n[Official documentation](https://www.cdc.gov/nchs/nhamcs/documentation/index.html).''',
        'pcr':f'''# PCR laboratory quality report\n\nSnapshot: {SNAPSHOT}. Publisher-reported real anonymized laboratory workflow logs, not patient visit records. The published MD5 matches the original ZIP.\n\n{pcr['process_logs']:,} process logs contain {pcr['event_documents']:,} event documents; {pcr['paired_intervals']:,} start/complete pairs qualify as activity intervals. The hierarchy contains {pcr['process_kind_counts']['sample']:,} sample processes, {pcr['process_kind_counts']['wellplate']} plate processes and {pcr['process_kind_counts']['controller']} controllers. UUID joins preserve the index hierarchy.\n\nActual timestamps span {pcr['first_timestamp']} to {pcr['last_timestamp']}. This is narrower than the publisher's advertised collection period. Timestamps are normalized using their explicit offsets; file order is not assumed chronological.\n\nOnly one start and one completion for the same process/activity UUID can form a duration, with matching labels and a nonnegative interval. Unmatched activity instances and events lacking invocation UUIDs remain in raw/prepared events and the pairing audit. Repeated projected payloads are retained because omitted nested payloads may differ. Engine state abandoned is not patient dropout. Shared plate waits cannot be summed into independent plate workload.\n\n{table(pd.read_csv(OUT/'pcr_activity_summary.csv').query("activity == 'Wait for plate validation' or activity == 'Import EPS File' or activity == 'Validate plate'")[['process_kind','activity','paired_activities','median_minutes','p95_minutes']])}\n\nThese are workflow elapsed intervals, not verified staff busy time or machine processing time. Delays do not prove their cause. Raw nested descriptions/payloads remain in the ZIP and are never executed.\n\n[Publisher record](https://zenodo.org/records/11617408).''',
        'opd':f'''# HospitalOPD quality report\n\nSnapshot: {SNAPSHOT}. The publisher describes these as anonymized observational outpatient records; this project has not independently verified the originating hospital or exact operational meaning of every timestamp.\n\n{opd['source_rows']:,} source rows contain {opd['patients']:,} patient IDs and {opd['appointments']:,} appointments. Stage extraction produces {opd['record_variants']:,} source record variants and {opd['lineage_associations']:,} raw-row/stage associations. Variants are not automatically independent services.\n\n{table(pd.read_csv(OUT/'opd_stage_grain_audit.csv'))}\n\nKnown malformed timestamps, negative intervals and reused service IDs are retained and flagged. Ambiguous service-to-visit links have null case_key in prepared events; all original associations remain in lineage. Multiple payload variants and intervals preceding appointment anchors are excluded from default interval summaries. No timestamps were swapped or imputed.\n\n{table(pd.read_csv(OUT/'opd_recorded_service_coverage.csv'))}\n\nRecorded service coverage is not an eligibility-based completion funnel. Sparse pharmacy records cannot establish dropout. Appointment and prescription timestamps do not establish actual physical arrival or first doctor contact. Raw field definitions, missingness and invalid timestamp counts are in opd_raw_dictionary_and_profile.csv.\n\n[HospitalOPD v1](https://data.mendeley.com/datasets/j2hd2239dr/1).''',
        'mimic_demo':f'''# MIMIC-IV-ED demo quality report\n\nSnapshot: {SNAPSHOT}. The user-supplied file is **MIMIC-IV-ED Demo v2.2**, confirmed by an exact match to the published SHA-256. Full restricted MIMIC access is unavailable.\n\nIt contains {mi['visits']} visits for {mi['patients']} patients. Median total ED stay is {mi['median_total_ed_stay_minutes']} minutes. This is exit minus entry, not door-to-doctor wait. MIMIC dates are de-identified; do not compare their calendar dates with unrelated sources.\n\n{table(pd.read_csv(OUT/'mimic_disposition_counts.csv'))}\n\n{mi['early_departure_visits']} visits have explicit LWBS, against-medical-advice or eloped dispositions. These are distinct categories, retained in full. A missing hadm_id occurs in {mi['missing_admission_link']} visits and is not treated as abandonment. The demo is small and selected; its descriptive results are not representative estimates. It contains no doctor-contact, lab workflow, roster or device-capacity data.\n\n[MIMIC-IV-ED Demo](https://physionet.org/content/mimic-iv-ed-demo/2.2/), [published checksums](https://physionet.org/files/mimic-iv-ed-demo/2.2/SHA256SUMS.txt).'''}
    for source,note in notes.items():
        write_report(source+'_data_quality_report',note+'\n\n## Fresh validation checks\n\n'+table(scoped[source]))
    dictionary='''# Current data dictionaries

Snapshot: 2026-11-19. All included analysis uses four observed sources. The full MIMIC dataset is unavailable; only the verified demo is included. No synthetic records are included.

- `prepared_data_dictionary_and_profile.csv`: every prepared field, dtype, missing count, cardinality and definition.
- `nhamcs_raw_dictionary.csv` and `nhamcs_raw_profile.csv`: all raw columns for each CDC year; official category labels and PDFs are under data/metadata and data/raw.
- `opd_raw_dictionary_and_profile.csv`: raw OPD field definitions, missingness and parsing problems.
- `mimic_raw_dictionary_and_profile.csv`: all nine original MIMIC demo columns.
- `pcr_raw_field_presence.csv`: raw YAML event-field inventory. The source archive preserves nested descriptions and payloads. Process UUID, activity UUID, lifecycle and timestamp are the pairing fields; index.txt defines the process hierarchy.

Identifiers are source-local. Preserve original null/sentinel meanings. A missing optional stage is not dropout. Compare durations only within compatible populations and metric definitions. Gzip CSV tables overlap in underlying information; their row counts cannot be added as a patient total.
'''
    write_report('data_dictionary',dictionary)
    main=f'''# Healthcare Friction Observatory: current data quality report

Updated **{SNAPSHOT}** from the files available in this project. This revision supersedes the mixed-source v3 notebooks and reports for the current real-data-only requirement. It is an update of existing downloads, not a claim that newer publisher releases were collected.

## Current scope

Exactly **four observed-data sources** are included. The MIMIC demo has now been incorporated into both the notebooks and reports. Full restricted MIMIC files are unavailable. Synthetic radiology, Synthea and emergency-simulation records are excluded from this package. HospitalOPD and PCR are treated according to their publishers' observational descriptions, not as independently audited hospital systems.

{table(catalog[['name','source_rows','row_unit','nature']])}

## Findings and limitations

- CDC: {summary['nhamcs_visits']:,} sampled visits; {summary['nhamcs_lbtc']:,} explicitly left before treatment completion; {summary['nhamcs_early_departure_union']:,} distinct visits have at least one early-departure flag. Category counts overlap. These are unweighted sample descriptions, not national rates.
- PCR: {pcr['event_documents']:,} event documents; {pcr['paired_intervals']:,} accepted paired activity intervals. Long plate-validation waits identify a workflow delay; neither a cause nor a patient dropout outcome is established.
- HospitalOPD: {opd['appointments']:,} appointments. Malformed timestamps, ambiguous service linkage and limited pharmacy coverage prevent treating recorded stage counts as a treatment-completion funnel.
- MIMIC demo: {mi['visits']} visits for {mi['patients']} patients; {mi['early_departure_visits']} explicit early-departure dispositions; median total ED stay {mi['median_total_ed_stay_minutes']} minutes. Total stay is not waiting before a doctor.

## Can the original questions be answered?

{table(coverage)}

**All six original questions are not fully answered.** More unrelated records do not establish one complete hospital journey or a real staffing intervention effect. No synthetic findings have been substituted for the missing evidence.

## Quality checks

All 15 included raw files are hash-verified. CDC hashes establish local file integrity; they are not publisher signatures. PCR and MIMIC demo have checked published checksums. Raw data are preserved unchanged.

The fresh preparation produced {len(checks)} aggregated checks. Hard structural/integrity failures: {summary['hard_integrity_failures']}. Rules flagging source data for review: {summary['data_quality_rules_flagging_records']}. Zero hard failures does **not** mean no data errors: OPD malformed/negative intervals and other issues remain explicitly flagged and excluded where necessary.

{table(checks[checks.affected>0])}

Four individual source reports contain full checks and interpretation. `prepared_data_dictionary_and_profile.csv` lists missingness for every prepared field; the raw profiles describe all selected source files. `independent_verification.json`, produced by notebook 02, checks source-to-output preservation and interval lineage separately from preparation. `notebook_execution.json`, written by the execution runner, records actual Jupyter-kernel execution results.

## Prepared files

{table(inventory)}

These are separate source tables; no cross-source patient join or combined funnel is created. The PCR event stream and interval table represent the same source at different grains. The OPD event table contains deduplicated record variants with raw-row lineage. Source-prefixed keys keep populations distinct.

## Deliverables and running them

1. `notebooks/01_real_data_collection_and_exploration.ipynb` regenerates preparation and reports from included raw files for all four sources.
2. `notebooks/02_real_data_quality_and_coverage.ipynb` independently checks the prepared outputs and shows current quality and coverage.
3. This report and the four source-specific reports are provided as Markdown and HTML. Dictionaries, audit CSVs, source URLs and hashes are included.

Extract the complete ZIP first. Install requirements.txt if needed, then run notebook 01 followed by 02. The notebooks resolve the extracted package by its data/metadata/source_manifest.json file and do not depend on the earlier folders. In Colab, upload and extract the ZIP, then open the notebooks. Local Jupyter-kernel execution is checked; the Colab UI itself is not tested. Large CSV.gz files can be read directly with Pandas and chunksize=50000. No new download or credentialed login is required for the included data.

## Attribution

CDC/NCHS: NHAMCS 2019–2022 public-use ED files. PCR: Greschner, Jan André (2024), PCR Lab Data, CC BY 4.0. HospitalOPD: batool, komal; Mehmood, Arshad; Zafar, Saad (2026), HospitalOPD v1, CC BY 4.0. MIMIC-IV-ED Demo v2.2: Johnson and colleagues (2023), Open Database License v1.0. Exact source URLs are in source_catalog.csv and data/metadata/source_manifest.json; the MIMIC file is the openly available demo, not restricted full-release data.
'''
    write_report('data_quality_report',main)
    print(json.dumps(summary,indent=2))
    return summary


def independent_validation():
    import yaml
    ed=read('nhamcs_visits.csv.gz')
    for year in range(2019,2023):
        with zipfile.ZipFile(next((ROOT/f'data/raw/nhamcs/{year}').glob('*.zip'))) as z:
            raw=pd.read_stata(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('.dta')))),columns=['HOSPCODE','PATCODE','WAITTIME','LOV','LWBS','LBTC','LEFTAMA','NODISP'],convert_categoricals=False)
        d=ed[ed.survey_year.eq(year)].reset_index(drop=True)
        for col in raw: assert raw[col].tolist()==d[col].tolist(),(year,col)
    flags=ed[['LWBS','LBTC','LEFTAMA']].eq(1).any(axis=1)
    assert flags.tolist()==ed.any_early_departure_recorded.tolist()
    assert ed.case_key.is_unique and ed.loc[ed.WAITTIME<0,'wait_minutes_reported'].isna().all()
    intervals=read('pcr_activity_intervals.csv.gz'); events=read('pcr_events.csv.gz'); processes=read('pcr_processes.csv.gz')
    assert events.event_key.is_unique and processes.process_key.is_unique
    assert not intervals.duplicated(['process_key','activity_instance']).any()
    s=intervals.merge(events[['event_key','timestamp_utc','activity_instance','lifecycle']],left_on='start_event_key',right_on='event_key',validate='one_to_one',suffixes=('','_raw'))
    e=intervals.merge(events[['event_key','timestamp_utc','activity_instance','lifecycle']],left_on='end_event_key',right_on='event_key',validate='one_to_one',suffixes=('','_raw'))
    assert len(s)==len(e)==len(intervals)
    assert s.lifecycle.eq('start').all() and e.lifecycle.eq('complete').all()
    assert s.activity_instance.eq(s.activity_instance_raw).all() and e.activity_instance.eq(e.activity_instance_raw).all()
    elapsed=(pd.to_datetime(e.timestamp_utc,utc=True,format='mixed')-pd.to_datetime(s.timestamp_utc,utc=True,format='mixed')).dt.total_seconds()/60
    assert np.allclose(elapsed,intervals.elapsed_minutes,rtol=0,atol=1e-8)
    with zipfile.ZipFile(ROOT/'data/raw/pcr/PCR_Lab_Data.zip') as z:
        for row in intervals.sample(40,random_state=20261119).itertuples(index=False):
            uuid=row.process_key.removeprefix('pcr:')
            docs=list(yaml.load_all(z.read(f'PCR_Lab_Data/{uuid}.xes.yaml'),Loader=yaml.CSafeLoader))
            a=docs[int(row.start_event_key.rsplit(':',1)[1])-1]['event']; b=docs[int(row.end_event_key.rsplit(':',1)[1])-1]['event']
            assert a['cpee:activity_uuid']==b['cpee:activity_uuid']==row.activity_instance
            delta=(pd.Timestamp(b['time:timestamp'])-pd.Timestamp(a['time:timestamp'])).total_seconds()/60
            assert abs(delta-row.elapsed_minutes)<1e-8
    opd=pd.read_csv(ROOT/'data/raw/opd/HospitalOPD-noname.csv',dtype='string',keep_default_na=False)
    lineage=read('opd_event_lineage.csv.gz',dtype='string'); oe=read('opd_events.csv.gz'); ov=read('opd_visits.csv.gz')
    assert oe.event_key.is_unique and ov.appointment_id.is_unique
    assert oe.loc[oe.ambiguous_visit_link,'case_key'].isna().all()
    for stage,col in [('appointment','appointment_id'),('prescription','prescription_order_id'),('lab','lab_id'),('imaging','imaging_request_id'),('pharmacy','pharmacy_sale_line_id')]:
        original=opd.loc[opd[col].str.strip().ne(''),'record_no'].astype(str)
        prepared=lineage.loc[lineage.source_activity.eq(stage),'source_row']
        assert sorted(original.tolist())==sorted(prepared.tolist()),stage
    assert lineage.event_key.isin(oe.event_key).all()
    raw=pd.read_csv(ROOT/'data/raw/mimic_demo/edstays.csv.gz')
    mi=read('mimic_demo_visits.csv.gz')
    for col in raw: assert raw[col].fillna('__MISSING__').tolist()==mi[col].fillna('__MISSING__').tolist(),col
    expected=(pd.to_datetime(raw.outtime)-pd.to_datetime(raw.intime)).dt.total_seconds()/60
    assert np.allclose(mi.total_ed_stay_minutes,expected)
    assert mi.case_key.is_unique
    catalog=pd.read_csv(OUT/'source_catalog.csv')
    assert set(catalog.source)=={'nhamcs','pcr','opd','mimic_demo'} and len(catalog)==4
    result={'passed':True,'checked_on':SNAPSHOT,'cdc_rows_compared_to_raw':len(ed),'pcr_intervals_reconciled_to_event_endpoints':len(intervals),
            'pcr_raw_document_pairs_spot_checked':40,'opd_lineage_associations_conserved':len(lineage),'mimic_original_rows_preserved':len(mi),
            'source_count':4,'synthetic_sources_included':False,'all_six_questions_fully_answerable':False}
    (OUT/'independent_verification.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    return result
