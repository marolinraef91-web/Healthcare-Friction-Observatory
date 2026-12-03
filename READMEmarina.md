# Healthcare Friction Observatory – Snowflake Data Warehouse

## 1. Project Overview

This repository contains the Snowflake data-warehouse layer for the **Healthcare Friction Observatory** project.

The Snowflake environment reads curated Parquet files stored in Azure through a configured Snowflake Storage Integration and External Stage. The loaded data is organized into a dimensional warehouse (`DW`) and an analytics layer (`MART`) to support analysis of patient journeys, waiting times, operational activity, and service-friction indicators across Emergency Department (ED), Outpatient Department (OPD), and laboratory data.

The Snowflake layer is responsible for:

- Connecting to curated data files in Azure.
- Creating the database and required schemas.
- Loading curated Parquet datasets into Snowflake tables.
- Generating surrogate IDs for OPD and laboratory interval records when they are not supplied in the files.
- Providing aggregated KPI tables for reporting and analysis.
- Running data-quality, row-count, key, and relationship validation queries.

> **Scope:** This repository is the SQL/database component. It is not a standalone desktop, web, or mobile application. Azure resources and the upstream process that creates curated Parquet files are configured outside these SQL scripts.

## 2. Repository Contents

| File | Description |
|---|---|
| `00_azure_setup_template.sql` | Creates/configures the Snowflake Storage Integration, Parquet file format, and external stage. |
| `02_create_load_validate.sql` | Creates database objects, loads curated datasets, and runs validation queries. |
| `ERD_healthcare_friction_v4.drawio` | Editable entity-relationship diagram. |
| `Healthcare_Friction_Database_Design.md` | Database design documentation. |
| `Healthcare_Friction_Data_Dictionary.xlsx` | Data dictionary for tables and columns. |
| `README.md` | Setup, configuration, execution, and deployment/access instructions. |

## 3. System Requirements

### Required software and services

- A Snowflake account with permission to open and execute SQL Worksheets.
- Access to a Microsoft Azure Storage account/container containing the curated Parquet datasets.
- A Snowflake role with the privileges required to create/use the database, schemas, storage integration, stage, file format, sequences, and tables. The exact privileges depend on the account's security configuration.
- A modern web browser to access the Snowflake web interface.
- diagrams.net (draw.io) or a compatible editor, only if you want to view/edit the ERD.
- Microsoft Excel or a compatible spreadsheet application, only if you want to view the data dictionary.

### Hardware

No special local hardware is required to execute the SQL scripts because query execution takes place in Snowflake. A computer capable of running a modern browser and a stable internet connection are sufficient for the documented workflow. Warehouse sizing and compute availability are managed in the Snowflake account.

### Local dependencies

There is no local Python package installation step for this repository's SQL workflow. The supplied SQL files are executed in Snowflake. The upstream ETL component that generates the curated Parquet files has its own dependencies and setup instructions.

## 4. Installation and Initial Setup

This section describes preparing access to run the supplied SQL. It does not create an Azure account or provision Azure storage resources.

1. Obtain access to the project's Snowflake account and confirm that your role can create or use the required database objects.
2. Obtain the Azure Storage account/container details and confirm that the curated Parquet folders have already been uploaded.
3. Download or clone this repository so that both SQL files are available locally.
4. Open the Snowflake web interface and create/open a SQL Worksheet.
5. Review `00_azure_setup_template.sql` and identify the tenant ID placeholder and Azure storage path that must be configured for your environment.
6. Follow your organization's Snowflake/Azure authorization process to grant the required access to the storage integration. Do not put credentials, access tokens, or secrets in this repository.

## 5. Configuration Instructions

### Azure and Snowflake objects

The SQL expects the following Snowflake objects:

- **Storage Integration:** `AZURE_HEALTHCARE_INT`
- **External Stage:** `HEALTHCARE_FRICTION_DB.STAGING.AZURE_CURATED_STAGE`
- **File Format:** `HEALTHCARE_FRICTION_DB.STAGING.PARQUET_FORMAT`

Before running `00_azure_setup_template.sql`:

1. Replace `<AZURE_TENANT_ID>` with the tenant ID supplied by the Azure/Snowflake administrator.
2. Confirm the Azure storage location and the exact case-sensitive curated folder path in the script.
3. Confirm that the Azure allowed-location configuration covers the intended container/path.
4. Have the appropriate administrator complete any Azure consent/authorization step required by the Storage Integration.
5. Keep credentials and private configuration outside source control. Do not commit secrets to GitHub.

The main loading script expects these curated folders under the configured stage:

```text
dim_source/
fact_ed_visits/
fact_opd_stage_intervals/
fact_lab_activity_intervals/
kpi_early_departure_by_source/
kpi_ed_by_arrival_hour/
kpi_ed_by_triage/
kpi_ed_by_year/
kpi_lab_activity/
kpi_lab_wait_by_hour/
kpi_opd_coverage/
kpi_opd_lab_tests/
kpi_opd_stage_by_hour/
kpi_opd_stage_intervals/
question_coverage/
```

### Database structure

The scripts create/use `HEALTHCARE_FRICTION_DB` with the following schemas:

- `STAGING` – external stage and Parquet file format.
- `DW` – fact and dimension tables.
- `MART` – KPI and question-coverage tables.

## 6. Execution Guide

Run the scripts in the following order from a Snowflake SQL Worksheet:

1. Open `00_azure_setup_template.sql`.
2. Replace the tenant ID placeholder and verify the Azure path/configuration.
3. Execute the setup script using a role with the required privileges.
4. Complete the required Azure authorization/consent step, if prompted by the configured environment.
5. Verify that the integration and stage can be described and that the expected Parquet files are visible. Example checks:

```sql
DESC STORAGE INTEGRATION AZURE_HEALTHCARE_INT;

DESC STAGE
  HEALTHCARE_FRICTION_DB.STAGING.AZURE_CURATED_STAGE;

LIST @HEALTHCARE_FRICTION_DB.STAGING.AZURE_CURATED_STAGE
  PATTERN = '.*[.]parquet';
```

6. Open `02_create_load_validate.sql` and execute it after the stage checks succeed.
7. Review the returned row counts, key checks, relationship checks, and date/hour coverage validation results.

### Important execution warning

The supplied loading statements use `TRUNCATE TABLE` followed by `COPY INTO`, and use `FORCE = TRUE`. This is a full-refresh pattern: existing rows in the target table are removed before the new files are loaded, and files may be loaded again even if previously loaded. Confirm that a refresh is intended and that the source files are ready before running the loading script. Do not run it against a shared/production environment without authorization and an agreed recovery plan.

### Local execution / deployed access

This component is not run as a local executable. The SQL is executed in the Snowflake SQL Worksheet. Access to the running environment is through the Snowflake account and workspace provisioned for the project. No public deployment URL is included in the supplied project files; ask the project/account administrator for the authorized Snowflake account URL and access details. Do not publish private account URLs or credentials in a public repository.

## 7. API Documentation

No REST API, GraphQL API, or application endpoint is implemented or documented in the supplied Snowflake source files. The database is accessed by running SQL in Snowflake. Therefore, API documentation is **not applicable to this database-only component**.

## 8. Executable Files and Deployment Package

The supplied project is a Snowflake SQL/data-warehouse component. It does not contain a compiled desktop/mobile application such as `.exe`, `.jar`, or `.apk`, and it does not provide a separately deployed web/mobile application. The executable project artifacts are the SQL scripts, which are run in Snowflake as described above.

The deployment environment is the project's Snowflake account plus its configured Azure Storage integration and curated data location. The repository does not contain a public deployment link. Obtain the approved Snowflake access URL from the project administrator if a link is required for assessment.

## 9. Data Warehouse (`DW`)

The `DW` schema contains the core fact and dimension tables.

### Fact tables

| Table | Purpose | Main fields |
|---|---|---|
| `FACT_ED_VISITS` | Emergency Department visit-level records and waiting-time indicators. | `CASE_KEY`, `SOURCE_SYSTEM`, `SURVEY_YEAR`, `WAIT_MINUTES_TO_PROVIDER`, `TOTAL_VISIT_MINUTES`, `EARLY_DEPARTURE`, `ARRIVAL_HOUR`, `TRIAGE_GROUP` |
| `FACT_OPD_STAGE_INTERVALS` | Time intervals recorded for stages in the outpatient patient journey. | `STAGE_INTERVAL_ID`, `CASE_KEY`, `PATIENT_KEY`, `STAGE`, `START_DATE`, `START_HOUR`, `ELAPSED_MINUTES` |
| `FACT_LAB_ACTIVITY_INTERVALS` | Laboratory process and activity intervals, including activities identified as waiting activities. | `LAB_INTERVAL_ID`, `PROCESS_KEY`, `PROCESS_KIND`, `ACTIVITY`, `IS_WAIT_ACTIVITY`, `START_DATE`, `START_HOUR`, `ELAPSED_MINUTES` |

### Dimension tables

| Table | Purpose |
|---|---|
| `DIM_SOURCE` | Describes each source system, its data unit, time coverage, supported questions, and limitations. |
| `DIM_DATE` | Date attributes such as year, quarter, month, day, and weekend indicator. |
| `DIM_HOUR` | Hour-of-day attributes, hour label, and day-period grouping. |

The supplied SQL loads `DIM_SOURCE` from the Azure stage, populates `DIM_DATE` from distinct non-null `START_DATE` values in the OPD and laboratory fact tables, and populates `DIM_HOUR` with all 24 hours (0–23).

### Source-system mapping

| Dataset / fact table | `SOURCE_SYSTEM` value |
|---|---|
| OPD | `opd` |
| Laboratory (PCR) | `pcr` |

The main SQL sets `SOURCE_SYSTEM` to `opd` for OPD rows and `pcr` for laboratory rows when the loaded value is `NULL`. Non-null source values are not overwritten, so curated Parquet values should use the expected labels.

### Surrogate IDs

The SQL creates two Snowflake sequences:

- `DW.STAGE_INTERVAL_SEQ` generates `STAGE_INTERVAL_ID` values for OPD interval rows where the incoming ID is `NULL`.
- `DW.LAB_INTERVAL_SEQ` generates `LAB_INTERVAL_ID` values for laboratory interval rows where the incoming ID is `NULL`.

## 10. Analytics Layer (`MART`)

The `MART` schema contains pre-aggregated tables intended for dashboards, reporting, and analytical queries.

| Area | Tables |
|---|---|
| Emergency Department | `KPI_EARLY_DEPARTURE_BY_SOURCE`, `KPI_ED_BY_ARRIVAL_HOUR`, `KPI_ED_BY_TRIAGE`, `KPI_ED_BY_YEAR` |
| Laboratory | `KPI_LAB_ACTIVITY`, `KPI_LAB_WAIT_BY_HOUR` |
| Outpatient Department | `KPI_OPD_COVERAGE`, `KPI_OPD_LAB_TESTS`, `KPI_OPD_STAGE_BY_HOUR`, `KPI_OPD_STAGE_INTERVALS` |
| Evidence coverage | `QUESTION_COVERAGE` |

`QUESTION_COVERAGE` documents project questions, their status, supporting sources and curated tables, and evidence limitations.

## 11. Validation and Reported Results

The supplied SQL includes checks for table row counts, empty tables, null/distinct keys, duplicate interval IDs, source-system relationships, date/hour dimension coverage, required fields, and schema metadata.

The original project documentation reports a latest loaded count of 190,885 rows in `DW` and 201 rows in `MART` (191,086 when added). It also reports zero unmatched records in the listed source relationship and date/hour coverage checks. These are **reported project results**, not a guarantee that the current Snowflake environment has those values. Rerun the validation queries after each full refresh and retain the actual execution output as evidence.

The SQL performs validation queries but the supplied table definitions do not declare explicit primary-key or foreign-key constraints. Validation query results should not be interpreted as proof that database constraints have been enforced.

## 12. Entity Relationship Diagram and Data Dictionary

- Open `ERD_healthcare_friction_v4.drawio` with diagrams.net (draw.io) to view or edit the ERD.
- Open `Healthcare_Friction_Data_Dictionary.xlsx` with Excel or a compatible spreadsheet application to review table and column definitions.
- `Healthcare_Friction_Database_Design.md` provides the accompanying database design documentation.

## 13. Technologies

- **Snowflake SQL** – database, schemas, warehouse tables, sequences, loading, and validation.
- **Microsoft Azure Storage** – storage location for curated Parquet files.
- **Snowflake Storage Integration** – Snowflake access to Azure storage.
- **Parquet** – columnar file format used for curated datasets and KPI outputs.

## 14. Security and Operational Notes

- Do not commit secrets, access tokens, private keys, or credentials to source control.
- Use an appropriately scoped Snowflake role and follow the account administrator's access policy.
- Treat the full-refresh load as destructive to the current contents of target tables until the replacement load succeeds.
- Verify the Azure stage contents before starting a load.
- Re-run validation after each refresh and save execution evidence.
- The SQL setup template may require environment-specific edits before it can run; do not execute it unchanged without checking the placeholders and Azure configuration.

## 15. Project

**Healthcare Friction Observatory**

The Snowflake layer provides a structured analytical foundation for studying healthcare service friction, including patient waiting times, ED early departures, OPD journey-stage intervals, and laboratory activity durations. It brings curated outputs from the upstream data pipeline into queryable warehouse and reporting tables.
