# Healthcare Friction Observatory

**Hospital Patient Journey & Operational Efficiency Analytics System**

Healthcare Friction Observatory is an end-to-end data engineering and analytics
project. It measures where patients wait, where care slows down and what could
be improved in hospital operations. It studies operational efficiency and the
patient journey, not diagnosis or treatment.

**Live dashboard:** https://marolinraef91-web.github.io/Healthcare-Friction-Observatory/

**Demo video:** https://drive.google.com/drive/folders/1NcKT_yLy7KC7YwZaSg0Fip8clfG-tYIk?usp=drive_link

## Core problem

Hospitals cannot easily see where friction builds up: long waits before a
doctor, slow laboratory stages, patients leaving before finishing care, and
unclear staffing needs. The data comes from separate sources that are not
linked by patient, so each result is reported with its own definition and limit.

## Questions the project supports

1. How long do patients wait before seeing a doctor?
2. Which departments have the longest waits?
3. Where are the laboratory bottlenecks?
4. How many patients leave before completing care?
5. Is staffing and equipment adequate?
6. What would adding staff or equipment change (what-if only)?

## What the project delivers

| Deliverable | Description |
|---|---|
| Data pipeline | Raw, processed and curated layers (Python, Parquet) with 34 automated tests |
| Cloud storage and warehouse | Azure Data Lake Storage, then a Snowflake star schema (STAGING, DW, MART) |
| Analytics and KPIs | Medians and P90, bottleneck ranking, written findings |
| Simulation | What-if queue scenarios (SimPy, synthetic assumptions, clearly labelled) |
| Dashboard | Interactive HTML dashboard, English and Arabic, light and dark themes |
| Documentation | Full project document, user manual, UML and ERD diagrams, test plan, bug report |

## Team and branches

| Member | Area | Branch |
|---|---|---|
| Mohamed Nabil (Team Leader) | Data collection and exploration | `feature/mohamed` |
| Marolin Raeef Shawky | Data engineering and ETL | `feature/marolin` |
| Marina Adel Bekhit | Database design and Snowflake | `feature/marina` |
| Marvey Adel Ramzy | Analytics and KPIs | `feature/marvey` |
| Manar Sherif Heshmat | Dashboard and integration | `feature/manar` |
| Abdallah Basem Hassan | Simulation and what-if | `feature/abdallah` |

All work is merged into `main` through pull requests.

## 1. System requirements

| Item | Requirement |
|---|---|
| Operating system | Windows, macOS or Linux |
| Python | 3.11 or newer (the project was run on 3.13) |
| Hardware | Any ordinary laptop; the full pipeline runs in about a minute and needs a few GB of free disk space |
| Browser | Any modern browser (for the dashboard) |
| Optional cloud accounts | Azure storage account (curated files) and a Snowflake account with permission to create a storage integration |

## 2. Installation

```
git clone https://github.com/marolinraef91-web/Healthcare-Friction-Observatory.git
cd Healthcare-Friction-Observatory
python -m venv .venv
.venv\Scripts\activate            # Windows (use: source .venv/bin/activate on macOS / Linux)
pip install -r requirements.txt   # packages for all parts
```

The ETL package also has its own list: `healthcare_friction_etl/requirements.txt`.

## 3. Configuration

- **No configuration is needed** to run the ETL, the tests, the analytics notebook on exported files, the simulation or the dashboard.
- **Azure upload (optional):** set the storage connection string as an environment variable in the current terminal. Never put it in code or commit it.
  `$env:AZURE_STORAGE_CONNECTION_STRING = "<connection string>"`
- **Snowflake (optional):** adapt and run `00_azure_setup_template.sql` (storage integration, Parquet file format, stage) with your own Azure details, then `02_create_load_validate.sql`.
- Patient-level CSV exports stay local: `.gitignore` excludes `**/data/*.csv`.

## 4. Execution guide

Run locally, from the repository root:

```
cd healthcare_friction_etl
python -m pytest                    # 34 ETL tests
python src/run_pipeline.py          # raw -> processed -> curated
python src/build_catalog.py         # writes docs/data_catalog.md and .json
```

Then, optionally:

1. **Snowflake:** run the two SQL scripts above (setup, then create, load and validate).
2. **Analytics:** run each query in `export_queries.sql`, save the results as `ed.csv`, `opd.csv`, `lab.csv`, `coverage.csv`, `questions.csv`, `sources.csv` in a `data/` folder, then run `Healthcare_Analysis.ipynb`. `Healthcare_KPIs.sql` and `verify_sql_parity.py` check the same numbers in SQL.
3. **Simulation:** `python simulation.py --engine simpy`, then `python -m unittest -v`.
4. **Dashboard:** open the live link above, or open `index.html` in a browser (it is a single self-contained file).

Step-by-step instructions with troubleshooting: [`healthcare_friction_etl/docs/user_manual.md`](healthcare_friction_etl/docs/user_manual.md).

## 5. API documentation

Not applicable. The project has no REST API. Its interfaces are files (Parquet, CSV) and SQL (Snowflake tables in the `DW` and `MART` schemas); see `Healthcare_Friction_Database_Design.md` and `Healthcare_Friction_Data_Dictionary.xlsx`.

## 6. Executable files and deployment link

| Item | Detail |
|---|---|
| Deployed web application | https://marolinraef91-web.github.io/Healthcare-Friction-Observatory/ (GitHub Pages, served from `index.html`) |
| Packaged application | None (no `.exe`, `.jar` or `.apk`); the project runs from source |
| Source code archive | GitHub: Code > Download ZIP |
| Demo video (2 to 4 minutes) | https://drive.google.com/drive/folders/1NcKT_yLy7KC7YwZaSg0Fip8clfG-tYIk?usp=drive_link |

## Where to find things

- ETL code, tests and run instructions: [`healthcare_friction_etl/README.md`](healthcare_friction_etl/README.md)
- User manual: [`healthcare_friction_etl/docs/user_manual.md`](healthcare_friction_etl/docs/user_manual.md)
- Project documents, UML diagrams, test plan, bug report: [`healthcare_friction_etl/docs/`](healthcare_friction_etl/docs/)
- Final submission files (documentation, presentation, description): [`submission/`](submission/)
- Demo video: https://drive.google.com/drive/folders/1NcKT_yLy7KC7YwZaSg0Fip8clfG-tYIk?usp=drive_link

## Data privacy

No patient-level exports or cloud keys are committed to this repository.
