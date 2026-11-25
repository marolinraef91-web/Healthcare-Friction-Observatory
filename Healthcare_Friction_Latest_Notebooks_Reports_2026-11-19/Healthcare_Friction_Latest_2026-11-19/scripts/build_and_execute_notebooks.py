"""Author and execute both notebooks in fresh Jupyter kernels, then package."""
from pathlib import Path
import hashlib
import json
import os
import sys
import time
import zipfile
import faulthandler

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps'))
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager

BOOT='''from pathlib import Path
import sys, json
import pandas as pd
candidates = [Path.cwd(), Path.cwd().parent, Path.cwd()/'step1_latest']
candidates += list(Path.cwd().glob('Healthcare_Friction_Latest_*'))
ROOT = next((p for p in candidates if (p/'data/metadata/source_manifest.json').exists()), None)
assert ROOT is not None, 'Extract the complete latest ZIP first, then open this notebook.'
sys.path.insert(0, str(ROOT/'scripts'))
if (ROOT/'.deps').exists(): sys.path.insert(0, str(ROOT/'.deps'))
import latest_workflow as work
import source_readers as readers
print('Current scope: four observed sources, including the MIMIC demo; no synthetic source.')
'''


def notebook(sections):
    cells=[]
    for kind,text in sections:
        cells.append(nbformat.v4.new_markdown_cell(text) if kind=='md' else nbformat.v4.new_code_cell(text))
    return nbformat.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':sys.version.split()[0]}})


def build():
    first=[
        ('md','# Real-data collection and exploration\n\nUpdated 19 November 2026. **Four sources:** CDC NHAMCS, PCR Lab Data, HospitalOPD and the verified MIMIC-IV-ED demo. Full MIMIC access is unavailable. Synthetic radiology, Synthea and emergency simulations are excluded. This notebook supersedes the previous mixed-source exploration.\n\nExtract the complete latest ZIP first. Install `requirements.txt` if dependencies are missing. Run all cells in order; this notebook rebuilds preparation and reports from included raw downloads. No network download is needed. Afterward run notebook 02. These datasets do not describe the same hospital or patients.'),
        ('code',BOOT),
        ('md','## Verify original files\nChecksums are compared with pinned provenance records. CDC hashes verify local integrity, not independent source certification. PCR and MIMIC demo have publisher-provided checksums. The original files remain unchanged.'),
        ('code','verified = work.verify_sources()\nreaders.CHECKS.clear()\nprint(pd.DataFrame(verified).groupby("source").size().rename("verified_files").to_string())'),
        ('md','## CDC NHAMCS: observed ED visits\nProfile every raw source variable and retain the selected operational fields and survey design variables. The four years are one source. Do not interpret blank/not-applicable waits as zero, or add overlapping departure flags as distinct visits. First-provider contact is not necessarily doctor contact.'),
        ('code','ed = readers.nhamcs()\nprint(pd.read_csv(ROOT/"reports/nhamcs_annual_summary.csv").to_string(index=False))\nprint("Distinct early-departure visits:", int(ed.any_early_departure_recorded.sum()))'),
        ('md','## PCR laboratory: real anonymized workflow logs\nParse all YAML documents using a safe loader. Link samples to plates by UUIDs. Only unique start/completion pairs yield durations. Process-engine abandonment is not patient dropout. Many sample waits share a plate dependency; do not sum them into independent plate workload.'),
        ('code','processes, lab_intervals = readers.pcr()\nlab_summary = pd.read_csv(ROOT/"reports/pcr_activity_summary.csv")\nprint(lab_summary[lab_summary.activity.eq("Wait for plate validation")].to_string(index=False))'),
        ('md','## HospitalOPD: recorded outpatient stages\nThe publisher describes observational data. Preserve the known malformed timestamps and linkage ambiguity as flags. A missing optional service does not prove noncompletion. Appointment/prescription times are not verified arrival/doctor-contact timestamps.'),
        ('code','import opd_reader\nopd_visits, opd_events = opd_reader.run()\nprint(pd.read_csv(ROOT/"reports/opd_recorded_service_coverage.csv").to_string(index=False))'),
        ('md','## MIMIC-IV-ED demo: now included\nThe supplied file matches the official demo checksum. It is real de-identified data, but only a small selected subset. Its entry-to-exit interval is total ED stay, not waiting for a doctor. Missing hospital admission links are not treated as dropout.'),
        ('code','mimic_visits = work.mimic()\nprint(pd.read_csv(ROOT/"reports/mimic_disposition_counts.csv").to_string(index=False))'),
        ('md','## Refresh all dictionaries and quality reports\nThe reports below are regenerated from the current run. All sources stay separate, with source-qualified identifiers. Structural checks passing does not erase known source errors. No hospital-wide or staffing claim is manufactured from unrelated files.'),
        ('code','summary = work.finalize()\nprint(pd.read_csv(ROOT/"reports/table_inventory.csv").to_string(index=False))'),
        ('md','## Current six-question coverage\nRead the main quality report and four source reports. This package updates the requested notebooks/reports; it does not claim that all original project questions are fully answerable.'),
        ('code','print(pd.read_csv(ROOT/"reports/question_coverage.csv").to_string(index=False))\nassert summary["source_count"] == 4\nassert summary["synthetic_sources_included"] is False\nassert summary["full_mimic_available"] is False')]
    second=[
        ('md','# Independent real-data quality and coverage checks\n\nUpdated 19 November 2026. Uses the same four observed sources as notebook 01, including the MIMIC demo. Run notebook 01 first if regenerating prepared files. This notebook validates source-to-output preservation and prints the current quality results; it does not call the earlier mixed-source analysis.'),
        ('code',BOOT),
        ('md','## Raw file integrity\nRecheck the package input files before evaluating prepared outputs.'),
        ('code','verified = work.verify_sources()\nassert len(verified) == 15'),
        ('md','## Independent source-to-output checks\nCompare original CDC identifiers, waits and dispositions for every visit; reconcile all PCR intervals to event endpoints and a reproducible sample to original YAML documents; conserve every expected OPD row-stage association; preserve all original MIMIC demo rows and calculate ED duration independently.'),
        ('code','verification = work.independent_validation()\nassert verification["passed"]'),
        ('md','## Source quality issues remain visible\nOPD parsing and negative intervals are data-quality issues, not silently repaired values. Missing CDC waits, overlapping departure flags and unpaired PCR activities require the documented exclusions. Read affected counts by their own rule/denominator; do not add them as distinct bad patients.'),
        ('code','checks = pd.read_csv(ROOT/"reports/validation_results.csv")\nprint(checks[checks.affected > 0].to_string(index=False))\nassert checks.loc[checks.severity.eq("error"),"affected"].sum() == 0\nprint("Structural checks pass; source data still contain flagged quality issues.")'),
        ('md','## Source scope and remaining questions\nNo synthetic data are included. The small MIMIC demo does not establish availability of the full restricted dataset. No cross-source patient matches or fictitious survey events are constructed.'),
        ('code','catalog = pd.read_csv(ROOT/"reports/source_catalog.csv")\nprint(catalog.to_string(index=False))\nprint(pd.read_csv(ROOT/"reports/question_coverage.csv").to_string(index=False))\nsummary = json.loads((ROOT/"reports/run_summary.json").read_text())\nassert summary["all_six_questions_fully_answerable"] is False\nassert set(catalog.source) == {"nhamcs","pcr","opd","mimic_demo"}')]
    for name,sections in [('01_real_data_collection_and_exploration.ipynb',first),('02_real_data_quality_and_coverage.ipynb',second)]:
        nb=notebook(sections);nbformat.validate(nb)
        nbformat.write(nb,ROOT/'notebooks'/name)


def execute():
    runtime=ROOT/'.runtime'
    kernel_dir=runtime/'kernels/python3';kernel_dir.mkdir(parents=True,exist_ok=True)
    (kernel_dir/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'Python 3','language':'python'}))
    env=os.environ.copy()
    env['PYTHONPATH']=str(ROOT/'.deps')+os.pathsep+env.get('PYTHONPATH','')
    env['IPYTHONDIR']=str(runtime/'ipython');env['JUPYTER_RUNTIME_DIR']=str(runtime/'jupyter')
    for folder in [runtime/'ipython',runtime/'jupyter']:folder.mkdir(exist_ok=True)
    results=[]
    for path in sorted((ROOT/'notebooks').glob('*.ipynb')):
        nb=nbformat.read(path,as_version=4)
        manager=KernelManager(kernel_name='python3',kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(runtime/'kernels')]))
        client=NotebookClient(nb,km=manager,timeout=600,startup_timeout=60,resources={'metadata':{'path':str(ROOT)}},allow_errors=False)
        started=time.perf_counter()
        print('Executing',path.name,flush=True)
        faulthandler.dump_traceback_later(60,repeat=True)
        client.execute(cwd=str(ROOT),env=env)
        faulthandler.cancel_dump_traceback_later()
        nbformat.validate(nb);nbformat.write(nb,path)
        code=[c for c in nb.cells if c.cell_type=='code']
        assert all(c.execution_count is not None for c in code)
        assert not any(o.output_type=='error' for c in code for o in c.outputs)
        results.append({'notebook':path.name,'code_cells':len(code),'executed_code_cells':len(code),'error_outputs':0,
                        'seconds':round(time.perf_counter()-started,2),'execution_method':'fresh local Jupyter kernel via nbclient','colab_ui_tested':False})
        print(json.dumps(results[-1]),flush=True)
    (ROOT/'reports/notebook_execution.json').write_text(json.dumps(results,indent=2))
    return results


def package():
    independent=json.loads((ROOT/'reports/independent_verification.json').read_text())
    assert independent['passed']
    source_catalog=(ROOT/'reports/source_catalog.csv').read_text()
    assert 'synthetic_simulation' not in source_catalog
    files=[p for p in ROOT.rglob('*') if p.is_file() and not any(part in {'.deps','.runtime','__pycache__','.ipynb_checkpoints'} for part in p.relative_to(ROOT).parts) and p.name not in {'FILE_MANIFEST.json','PACKAGE_CHECK.json'}]
    manifest=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(files)]
    (ROOT/'FILE_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
    files.append(ROOT/'FILE_MANIFEST.json')
    dest=ROOT.parent/'deliverables/latest_2026-11-19';dest.mkdir(parents=True,exist_ok=True)
    archive_path=dest/'Healthcare_Friction_Latest_Notebooks_Reports_2026-11-19.zip'
    prefix='Healthcare_Friction_Latest_2026-11-19'
    with zipfile.ZipFile(archive_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(files): z.write(p,prefix+'/'+p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(archive_path) as z:
        assert z.testzip() is None
        for row in manifest:
            data=z.read(prefix+'/'+row['path']);assert hashlib.sha256(data).hexdigest()==row['sha256']
    result={'zip':str(archive_path),'zip_mib':round(archive_path.stat().st_size/2**20,2),'zip_members':len(files),
            'zip_sha256':hashlib.sha256(archive_path.read_bytes()).hexdigest(),'all_payload_hashes_verified':True,
            'observed_sources':4,'synthetic_sources':0,'notebooks':2,'notebook_execution':json.loads((ROOT/'reports/notebook_execution.json').read_text())}
    (dest/'PACKAGE_CHECK.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    if '--package-only' not in sys.argv:
        build();execute()
    package()
