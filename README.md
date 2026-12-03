# Healthcare Friction Observatory

**Hospital Patient Journey & Operational Efficiency Analytics System**

Healthcare Friction Observatory is a data and analytics project that looks at
where patients wait, where care slows down and what could be improved in
hospital operations. It studies operational efficiency and the patient journey,
not diagnosis or treatment.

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
| Data pipeline | Raw, processed and curated layers (Python, Parquet) with tests |
| Cloud storage and warehouse | Azure Data Lake, then a Snowflake star schema (STAGING, DW, MART) |
| Analytics and KPIs | Medians and P90, bottleneck ranking, written findings |
| Simulation | What-if queue scenarios (synthetic assumptions, clearly labelled) |
| Dashboard | English and Arabic, light and dark themes |
| Documentation | Full project document, user manual, UML and ERD diagrams, test plan, bug report |

## Team and branches

| Part | Area | Branch |
|---|---|---|
| Person 1 | Data collection and exploration | `feature/<name>` |
| Person 2 | Data engineering and ETL | `feature/<name>` |
| Person 3 | Database design and Snowflake | `feature/<name>` |
| Person 4 | Analytics and KPIs | `feature/<name>` |
| Person 5 | Simulation | `feature/<name>` |
| Person 6 | Dashboard | `feature/<name>` |
| Whole project | README, user manual, shared docs | `feature/project-docs` |

(Replace `<name>` with each member's real branch name.)

## Where to find things

- ETL code, tests and run instructions: [`healthcare_friction_etl/README.md`](healthcare_friction_etl/README.md)
- User manual: [`healthcare_friction_etl/docs/user_manual.md`](healthcare_friction_etl/docs/user_manual.md)
- Project documents, diagrams, test plan, bug report: [`healthcare_friction_etl/docs/`](healthcare_friction_etl/docs/)

## Data privacy

No patient-level exports or cloud keys are committed to this repository.
