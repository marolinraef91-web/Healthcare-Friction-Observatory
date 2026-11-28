# Latest notebooks and quality reports

Updated **19 November 2026**. This is the current package for the user's real-data-only requirement. It replaces the older mixed-source notebooks/reports for current use. It does not claim all six original project questions are fully answerable.

Exactly four observed sources are included: CDC NHAMCS ED 2019–2022, PCR Lab Data, HospitalOPD v1, and MIMIC-IV-ED Demo v2.2. The MIMIC file is the verified 222-visit demo, not the full restricted dataset. Full MIMIC access is unavailable. PCR and HospitalOPD are treated as observational according to publisher descriptions. No synthetic dataset is included.

## Open these files

1. `notebooks/01_real_data_collection_and_exploration.ipynb`: complete current source exploration and preparation, including the MIMIC demo.
2. `notebooks/02_real_data_quality_and_coverage.ipynb`: independent validation and current six-question coverage.
3. `reports/data_quality_report.html` (or `.md`): consolidated findings and limitations.
4. `reports/nhamcs_data_quality_report.html`, `pcr_data_quality_report.html`, `opd_data_quality_report.html`, and `mimic_demo_data_quality_report.html`: source-specific reports, with matching Markdown versions.
5. `reports/data_dictionary.md` and the dictionary/profile CSVs: updated field definitions, types and missingness.
6. `reports/notebook_execution.json` and `independent_verification.json`: actual notebook execution and source-to-output check results.

## Run

Extract the ZIP first; it contains all raw input files and prepared tables needed by the notebooks. Install requirements.txt in your Python environment, then run notebook 01 followed by notebook 02. In Colab, upload/extract the ZIP under /content, open the notebooks and install missing dependencies. Local execution is verified in separate Jupyter kernels; the Colab UI itself is not tested. Offline analysis needs no dataset downloads or credentials after dependencies are installed.

Read gzip CSVs directly with pandas.read_csv. Use selected columns and chunksize=50000 for larger event tables. Keep the PCR raw ZIP compressed unless inspecting original logs.

`scripts/build_and_execute_notebooks.py` rebuilds the notebooks, executes both in new Jupyter kernels, and creates a verified archive. Scripts rely only on this package's paths. `data/metadata/source_manifest.json` pins original source hashes; `FILE_MANIFEST.json` records package payload hashes. Installed dependency directories and execution caches are excluded from the ZIP.

## Interpretation

Sources stay separate. They do not represent the same patients or one hospital. CDC first-provider wait is not doctor-only wait. MIMIC total stay is not queue wait. PCR engine abandonment is not patient dropout. Missing OPD services are not an intended-care-plan completion funnel. Source quality issues are preserved and flagged, not hidden by zero-filling or invented events. Real staffing adequacy and added-resource effects remain unestablished.

This update uses the latest files available in the project; it is not a claim to have downloaded newer publisher releases on 19 November.
