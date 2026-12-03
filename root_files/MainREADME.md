# Healthcare Friction Observatory

A data engineering and analytics project focused on understanding friction across the healthcare journey, identifying operational bottlenecks, and exploring improvement scenarios using analytics and simulation.

## Project Overview

The project combines healthcare-related data collection, ETL, cloud storage, Snowflake warehousing, patient-journey analytics, operational KPIs, simulation, and a dashboard for decision support. Synthetic data and simulated results must be clearly distinguished from observed or source-derived data.

## Project Components

| Component | Responsibility | Main technologies |
|---|---|---|
| Person 1 – Data Collection & Exploration | Collect, inspect and prepare source datasets | Python, Pandas |
| Person 2 – ETL & Data Engineering | Clean, transform, validate and organize data | Python, Pandas, Parquet, Azure |
| Person 3 – Snowflake | Configure warehouse objects, load data and validate tables | Snowflake SQL |
| Person 4 – Data Analytics & KPIs | Analyze patient journey, waiting times, length of stay, bottlenecks and resource usage | Python, Pandas, SQL, Matplotlib |
| Person 5 – Simulation & What-if Analysis | Simulate queues and compare operational scenarios | Python, SimPy, Pandas, Matplotlib |
| Person 6 – Dashboard | Present approved aggregate KPIs and scenario results | HTML, CSS, JavaScript / dashboard tooling |

## Deployment & Execution

### Live Deployment

- **Live Dashboard:** [Healthcare Friction Observatory – GitHub Pages](https://marolinraef91-web.github.io/Healthcare-Friction-Observatory/)
- **Source Code Repository:** [Healthcare Friction Observatory – GitHub](https://github.com/marolinraef91-web/Healthcare-Friction-Observatory)

Open the live dashboard using a modern web browser with JavaScript enabled. The GitHub repository contains the project source; the GitHub Pages URL is the live dashboard address supplied by the project team.

### System Requirements

**Hardware**
- Standard laptop or desktop computer.
- 8 GB RAM recommended for local development; actual needs depend on dataset size.
- At least 1 GB free disk space recommended for source files, environments and generated outputs.
- No GPU required for the documented workflows.

These are recommended development specifications, not benchmarked minimum requirements.

**Software**
- Windows, macOS or Linux for Python-based components.
- Python 3.10 or later recommended, subject to each component's dependencies.
- pip and Git.
- Jupyter Notebook/JupyterLab for notebook-based analysis.
- A modern browser such as Chrome, Edge, Firefox or Safari.
- Authorized Azure Data Lake Storage Gen2 and Snowflake access for cloud-based stages.

Install each component's dependencies from its own `requirements.txt`. Relevant packages across the project include Pandas, NumPy, Matplotlib, SimPy, Parquet tooling and Azure SDK packages.

### Installation Steps

1. Clone the project repository:

   ```bash
   git clone https://github.com/marolinraef91-web/Healthcare-Friction-Observatory.git
   cd Healthcare-Friction-Observatory
   ```

2. Open the folder for the component you want to run. Components may have separate dependency files and virtual environments.

3. For the ETL component, create and activate a virtual environment from its directory:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

4. Repeat the environment setup for analytics and simulation components using their respective `requirements.txt` files, where provided.

### Configuration Instructions

- **Source data:** obtain the prepared source datasets from the data collection handoff and place them in the input locations documented by the relevant component README. For the ETL component, the documented raw input directory is `data/raw/`.
- **ETL output:** the ETL workflow generates processed and curated data layers and a data catalog. Refer to the ETL README for exact folder names and script options.
- **Azure:** for authorized ADLS Gen2 uploads, configure the storage account and target container (`healthcare-friction`). Set `AZURE_STORAGE_CONNECTION_STRING` as a private environment variable. Never commit credentials or connection strings to Git.
- **Snowflake:** configure the required storage integration, stage, warehouse/database/schema objects and access roles using Person 3's Snowflake instructions. Validate loaded data against the data catalog.
- **Analytics:** provide the Snowflake-exported CSV files using the exact filenames and directory expected by Person 4's analysis code. Confirm the schema and column names before running notebooks or SQL queries.
- **Simulation:** review the scenario assumptions and configuration in Person 5's files. Simulation output is synthetic unless explicitly calibrated and validated against suitable operational data.
- **Dashboard:** the published dashboard is available at the Live Deployment link above. The supplied HTML preview uses embedded data; do not assume it automatically queries Snowflake or refreshes when warehouse tables change. Update approved aggregate data before publishing changes.

Do not use identifiable patient information in public repositories or dashboards. Use approved, de-identified or synthetic data and publish aggregate results only.

### Execution Guide

Run the components in the following order. Exact script names and working directories should be taken from each component's README and the repository contents.

1. **Data collection and exploration – Person 1:** download or prepare the approved datasets, inspect schemas and data quality, and hand off the prepared files.
2. **ETL – Person 2:** from the ETL component directory, install its requirements and run the documented tests and pipeline:

   ```bash
   python -m pytest
   python src/run_pipeline.py
   python src/build_catalog.py
   ```

   Confirm the actual test output and generated data catalog before proceeding.

3. **Azure upload – Person 2 (if required):** preview the upload before writing to cloud storage:

   ```bash
   python src/upload_azure.py --container healthcare-friction --dry-run
   ```

   Only run the upload without `--dry-run` after confirming the destination, credentials and permissions.

4. **Snowflake – Person 3:** follow the Snowflake setup, load and validation instructions. Confirm that expected tables and row counts are present.
5. **Analytics and KPIs – Person 4:** provide the required CSV exports, open the analysis notebook(s), execute the cells in order, run the SQL queries in the intended Snowflake environment, and review KPI tables, plots and findings. Check the notebook README for exact filenames and commands.
6. **Simulation – Person 5:** from the simulation directory, install its requirements and run:

   ```bash
   python simulation.py --engine simpy
   python -m unittest -v
   ```

   The team previously reported a SimPy 4.1.2 run with four passing unit tests. Re-run the commands in the current environment and use the current terminal output as the definitive result. Scenario results are based on simulation assumptions and must not be presented as measured hospital outcomes.

7. **Dashboard – Person 6:** open the [live dashboard](https://marolinraef91-web.github.io/Healthcare-Friction-Observatory/) in a browser. For local review, open the supplied HTML dashboard file if present in the project package. Confirm that displayed data matches the latest approved aggregate analytics and simulation outputs.

### API Documentation

No custom REST or GraphQL API is documented for the project. The documented interfaces are Python command-line scripts, Jupyter notebooks, CSV/Parquet file handoffs, Azure Storage SDK integration and Snowflake SQL. If a backend API is added in a future version, document its endpoints, authentication, request/response formats and error codes in a separate API reference.

### Executable Files & Deployment Link

| Deliverable | Availability / access |
|---|---|
| Source code | [GitHub Repository](https://github.com/marolinraef91-web/Healthcare-Friction-Observatory) |
| Live web dashboard | [GitHub Pages Deployment](https://marolinraef91-web.github.io/Healthcare-Friction-Observatory/) |
| Python scripts and notebooks | Run locally using the relevant component's Python environment |
| Snowflake SQL scripts | Run in an authorized Snowflake environment |
| Native compiled application (`.exe`, `.jar`, `.apk`) | Not supplied; the project is delivered as data engineering scripts, SQL, notebooks and a web dashboard |

### Troubleshooting

- **Python module not found:** activate the correct virtual environment and install the component's `requirements.txt`.
- **Input file not found:** confirm that the upstream handoff is complete and that filenames, extensions and paths match the code configuration.
- **CSV/schema mismatch:** inspect column names, data types, date formats and delimiters before rerunning the analysis.
- **Azure authentication or upload error:** verify the storage account, container, environment variable and assigned permissions. Do not paste secrets into logs or source code.
- **Snowflake load or access error:** check the configured integration, stage, role grants and file format with the Snowflake administrator.
- **Different simulation results:** verify scenario parameters, random seed (if configured), package versions and engine selection.
- **Dashboard shows old values:** the HTML preview may contain embedded data. Regenerate or update its approved aggregate data and redeploy the updated dashboard.

## Data Privacy and Limitations

Use synthetic or appropriately de-identified datasets. Do not publish personal health information, patient identifiers, credentials or private connection strings. Interpret simulated scenarios as estimates under stated assumptions, not as guaranteed operational improvements. Document dataset provenance, metric definitions, exclusions and known data-quality limitations alongside the analysis results.
