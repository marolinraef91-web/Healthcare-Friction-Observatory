# Person 1 — Data Collection & Exploration

## 1. Purpose and scope
This component collects the selected public operational datasets, verifies their source hashes, explores their structure and quality, and prepares documented outputs for the ETL handoff. It does not diagnose patients or combine records from different source populations into a single patient history.

The active sources and their limitations are described in `docs/source_selection.md`, `reports/data_dictionary.md`, and `reports/data_quality_report.md`. The notebook and reports are the authoritative project-specific references.

## 2. Package contents
- `scripts/download.py` — downloads the pinned public source files and verifies the recorded hashes.
- `scripts/explore.py` — creates the exploration outputs and quality summaries.
- `scripts/load_data.py` — helper for loading/preparing the selected source files.
- `scripts/build_notebook.py` — notebook-generation utility.
- `scripts/verify_and_benchmark.py` — verification and loading benchmark utility.
- `scripts/package_handoff.py` — creates the handoff package.
- `notebooks/01_operational_data_collection_and_exploration.ipynb` — self-contained exploration notebook.
- `data/` — raw and prepared input data supplied with this package.
- `reports/` — data dictionary, quality report, run summary, verification and benchmark evidence.
- `docs/` — source selection, integration contract and Colab/handoff instructions.

## 3. System requirements

### Software
- Python 3.10 or newer recommended.
- pip.
- Dependencies listed in `requirements.txt` (`pandas` and `numpy`).
- Jupyter Notebook or JupyterLab to run the notebook locally; Google Colab can be used by uploading the notebook and its required data files.
- Internet access for the source download step.

### Hardware
- A laptop/desktop with sufficient disk space for approximately 16 MiB of source downloads plus generated outputs.
- 4 GB RAM recommended for a comfortable local run; actual needs depend on available memory and concurrent applications.
- No GPU is required.

## 4. Installation
Open a terminal in this directory (the directory containing this README):

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for the current terminal only, or invoke `.venv\Scripts\python.exe` directly. On macOS/Linux, create and activate the virtual environment with `python3 -m venv .venv` and `source .venv/bin/activate`.

## 5. Configuration
No API key or private credential is required for the documented public-source download workflow. Source URLs, dataset versions, sizes and expected hashes are recorded in `data/metadata/sources.json`. Do not replace a source file without updating and reviewing its provenance metadata.

The package includes source files and prepared outputs. If a file is missing or you intentionally want to refresh the source downloads, run the downloader. Do not upload patient-level or otherwise restricted data to a public repository. Review the source licences and attribution requirements before redistributing downloaded files.

## 6. Execution guide

Run from this folder:

```powershell
python scripts/download.py
python scripts/explore.py
```

Open `notebooks/01_operational_data_collection_and_exploration.ipynb` in Jupyter and select **Run All** to reproduce the notebook workflow. The notebook also contains a bootstrap path for Colab; upload the notebook and the required project data when using Colab.

The scripts are also available individually. `scripts/verify_and_benchmark.py` reproduces verification/benchmark evidence, while `scripts/package_handoff.py` prepares a handoff package. Check each script's `--help` output before using optional arguments, if available.

### Expected outputs
- `data/raw/` — source downloads.
- `data/exploration/` — compact exploratory tables with provenance/quality flags.
- `reports/` — profiling, data-quality, dictionary and verification evidence.

## 7. Configuration/API documentation
This component does not expose a REST, GraphQL or other application API. Its interface consists of Python scripts, notebook cells, local files and the documented handoff contract in `docs/integration_contract.md`. No API credentials are needed for the public download workflow.

## 8. Executable files and deployment
No compiled `.exe`, `.jar` or `.apk` is supplied. This is a Python/notebook data-preparation component and is executed locally using the commands above. No hosted web/mobile application or deployment URL is supplied or claimed. The notebook can be opened in Colab, but this is a way to execute the notebook, not a deployed application.

## 9. Handoff and interpretation
Read `docs/integration_contract.md` before joining or transforming these outputs downstream. Sources are intentionally kept distinct: the OPD, radiology and resource datasets do not represent one shared patient population. Resource snapshots have a different time grain and must not be joined to events without a validated temporal key. Missing records must not automatically be labelled as patient abandonment.

The source-specific findings and unsupported questions are documented in `reports/data_quality_report.md`. In particular, the available data do not establish a universal hospital-wide journey, staffing adequacy, or the cause of every observed delay.

## 10. Reproducibility and troubleshooting
- If download verification fails, do not bypass the hash check; inspect the source version and metadata first.
- If a notebook cannot find files, run it from the project root or follow `docs/colab_and_handoff.md`.
- If a package is missing, activate the intended virtual environment and reinstall `requirements.txt`.
- Keep generated outputs and raw data provenance together when handing the component to Person 2.

## 11. Executable/deployment status
**Local execution:** supported through Python scripts and Jupyter.
**Packaged desktop/mobile executable:** not included.
**Hosted deployment URL:** not applicable / not provided.
