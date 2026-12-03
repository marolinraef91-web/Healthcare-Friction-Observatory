# Healthcare Friction Observatory – Snowflake Data Warehouse

## Overview

This repository contains the Snowflake data-warehouse layer for the **Healthcare Friction Observatory** project.

The Snowflake environment reads curated Parquet files stored in Azure through a configured Snowflake Storage Integration and External Stage. The loaded data is organized into a dimensional warehouse (`DW`) and an analytics layer (`MART`) to support analysis of patient journeys, waiting times, operational activity, and service-friction indicators across Emergency Department (ED), Outpatient Department (OPD), and laboratory data.

The Snowflake layer is responsible for:

- Connecting to curated data files in Azure.
- Creating the database and required schemas.
- Loading curated Parquet datasets into Snowflake tables.
- Generating surrogate IDs for OPD and laboratory interval records when they are not supplied in the files.
- Providing aggregated KPI tables for reporting and analysis.
- Running data-quality, row-count, key, and relationship validation queries.

> **Scope note:** This README documents the SQL implementation supplied for this Snowflake layer. Azure resources, integration credentials, and the upstream process that creates the curated Parquet files are configured outside this SQL script.

---

## Architecture

```text
                 Azure Storage
             Curated Parquet Files
                       |
                       | Snowflake Storage Integration
                       | + External Stage
                       v
              Snowflake STAGING
          AZURE_CURATED_STAGE
                       |
                       | COPY INTO
                       v
          +--------------------------+
          |  HEALTHCARE_FRICTION_DB  |
          +--------------------------+
                       |
              +--------+--------+
              |                 |
              v                 v
        DW (Warehouse)      MART (Analytics)
              |                 |
       Fact Tables          KPI Tables
       Dimensions           Question Coverage
              |                 |
              +--------+--------+
                       |
                Reporting / Analysis
```

### Snowflake database structure

```text
HEALTHCARE_FRICTION_DB
|
+-- STAGING
|   +-- AZURE_CURATED_STAGE
|   +-- PARQUET_FORMAT
|
+-- DW
|   +-- FACT_ED_VISITS
|   +-- FACT_OPD_STAGE_INTERVALS
|   +-- FACT_LAB_ACTIVITY_INTERVALS
|   +-- DIM_SOURCE
|   +-- DIM_DATE
|   +-- DIM_HOUR
|   +-- STAGE_INTERVAL_SEQ
|   +-- LAB_INTERVAL_SEQ
|
+-- MART
    +-- KPI_EARLY_DEPARTURE_BY_SOURCE
    +-- KPI_ED_BY_ARRIVAL_HOUR
    +-- KPI_ED_BY_TRIAGE
    +-- KPI_ED_BY_YEAR
    +-- KPI_LAB_ACTIVITY
    +-- KPI_LAB_WAIT_BY_HOUR
    +-- KPI_OPD_COVERAGE
    +-- KPI_OPD_LAB_TESTS
    +-- KPI_OPD_STAGE_BY_HOUR
    +-- KPI_OPD_STAGE_INTERVALS
    +-- QUESTION_COVERAGE
```

---

## Entity Relationship Diagram

The editable ERD is stored in this repository as `ERD_healthcare_friction_v4.drawio`. Open it with diagrams.net (draw.io) to view or edit it.

---

## Data Warehouse (`DW`)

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

The supplied SQL creates all three dimension tables and loads `DIM_SOURCE` from the Azure stage. It also populates `DIM_DATE` from distinct non-null `START_DATE` values in the OPD and laboratory fact tables, and populates `DIM_HOUR` with all 24 hours (0–23).

### Source-system mapping

The current source-system values used in the warehouse are:

| Dataset / fact table | `SOURCE_SYSTEM` value |
|---|---|
| OPD | `opd` |
| Laboratory (PCR) | `pcr` |

The main SQL script sets `SOURCE_SYSTEM` to `opd` for OPD rows and `pcr` for laboratory rows when the loaded value is `NULL`. These updates run before relationship validation. Non-null source values are not overwritten by these statements, so the curated Parquet values should use the expected labels.

### Surrogate IDs

The SQL creates two Snowflake sequences:

- `DW.STAGE_INTERVAL_SEQ` generates `STAGE_INTERVAL_ID` values for OPD interval rows where the incoming ID is `NULL`.
- `DW.LAB_INTERVAL_SEQ` generates `LAB_INTERVAL_ID` values for laboratory interval rows where the incoming ID is `NULL`.

The script temporarily allows these ID columns to be nullable during loading, fills missing IDs using the relevant sequence, and then sets the columns back to `NOT NULL`.

---

## Analytics layer (`MART`)

The `MART` schema contains pre-aggregated tables intended for dashboards, reporting, and analytical queries.

### Emergency Department KPIs

| Table | Analytical purpose |
|---|---|
| `KPI_EARLY_DEPARTURE_BY_SOURCE` | Early-departure counts and percentages by source and departure type. |
| `KPI_ED_BY_ARRIVAL_HOUR` | ED visit volume, valid waiting-time counts, median/P90 waiting time, and early departures by arrival hour. |
| `KPI_ED_BY_TRIAGE` | Waiting-time and early-departure indicators by triage group. |
| `KPI_ED_BY_YEAR` | Yearly ED visit, waiting-time, and early-departure indicators. |

### Laboratory KPIs

| Table | Analytical purpose |
|---|---|
| `KPI_LAB_ACTIVITY` | Activity-level counts and elapsed-time statistics by process kind and activity. |
| `KPI_LAB_WAIT_BY_HOUR` | Laboratory activity/waiting-time statistics by start hour. |

### Outpatient Department KPIs

| Table | Analytical purpose |
|---|---|
| `KPI_OPD_COVERAGE` | Coverage of recorded patient-journey stages. |
| `KPI_OPD_LAB_TESTS` | Elapsed-time statistics by laboratory test name. |
| `KPI_OPD_STAGE_BY_HOUR` | OPD stage interval statistics by start hour. |
| `KPI_OPD_STAGE_INTERVALS` | Overall elapsed-time statistics by OPD stage. |

### Evidence coverage

`QUESTION_COVERAGE` documents project questions, their status, supporting sources and curated tables, and evidence limitations. It helps distinguish questions supported by the available data from questions with incomplete or limited evidence.

---

## Azure-to-Snowflake connectivity

Snowflake accesses the curated Parquet files in Azure through the following configured objects:

- **Storage Integration:** `AZURE_HEALTHCARE_INT`
- **External Stage:** `HEALTHCARE_FRICTION_DB.STAGING.AZURE_CURATED_STAGE`
- **File Format:** `HEALTHCARE_FRICTION_DB.STAGING.PARQUET_FORMAT`

The SQL uses the external stage as the source for `COPY INTO` commands. The setup template `00_azure_setup_template.sql` creates the Storage Integration, Parquet file format, and external stage (after the tenant ID and Azure path are configured). The main script `02_create_load_validate.sql` then reads folders under the curated stage, including:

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

The setup template includes `DESC STORAGE INTEGRATION`, `DESC STAGE`, and `LIST` checks. The main SQL also checks the configured integration and stage. These checks require the executing role to have the necessary privileges and Azure access to be configured.

### Connectivity checks

```sql
DESC STORAGE INTEGRATION AZURE_HEALTHCARE_INT;

DESC STAGE
  HEALTHCARE_FRICTION_DB.STAGING.AZURE_CURATED_STAGE;

LIST @HEALTHCARE_FRICTION_DB.STAGING.AZURE_CURATED_STAGE
  PATTERN = '.*[.]parquet';
```

Azure credentials, allowed locations, and integration setup should be managed securely in Snowflake/Azure configuration. Do not commit secrets, access tokens, or private credentials to the repository.

---

## Data loading workflow

The supplied SQL follows this workflow:

1. **Create database and schemas**
   - Creates `HEALTHCARE_FRICTION_DB`.
   - Creates `STAGING`, `DW`, and `MART`.

2. **Set up and check Azure access**
   - Run `00_azure_setup_template.sql` after replacing the tenant ID placeholder and confirming the Azure path.
   - Describes the storage integration and external stage.
   - Lists available Parquet files in the stage.

3. **Create warehouse and mart tables**
   - Creates the three fact tables.
   - Creates the three dimension tables.
   - Creates the KPI and question-coverage tables.

4. **Load source and fact data**
   - Loads `DIM_SOURCE`.
   - Loads `FACT_ED_VISITS`.
   - Loads OPD and laboratory interval data.

5. **Generate missing interval IDs**
   - Uses Snowflake sequences for missing OPD and laboratory IDs.

6. **Load analytical tables**
   - Loads the KPI datasets and `QUESTION_COVERAGE` from their respective Azure folders.

7. **Validate the loaded data**
   - Checks table row counts and empty tables.
   - Checks null and distinct key counts.
   - Checks duplicate interval IDs.
   - Checks source-system relationships for ED, OPD, and laboratory records.
   - Checks date and hour dimension coverage for the relevant fact records.
   - Reviews table structures and column metadata.

### Loading behavior

The loading statements use:

```sql
TRUNCATE TABLE <target_table>;

COPY INTO <target_table>
FROM @HEALTHCARE_FRICTION_DB.STAGING.AZURE_CURATED_STAGE/<folder>/
FILE_FORMAT = (
    FORMAT_NAME = 'HEALTHCARE_FRICTION_DB.STAGING.PARQUET_FORMAT'
)
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
ON_ERROR = ABORT_STATEMENT
FORCE = TRUE;
```

This is a **full-refresh loading pattern** for the target tables: existing rows are removed before the new files are loaded. `FORCE = TRUE` instructs Snowflake to load files again even if they were previously loaded. Run the script with this behavior in mind.

---

## Latest loaded data counts

The latest reported row counts for the Snowflake layers are:

| Layer | Row count |
|---|---:|
| `DW` | 190,885 |
| `MART` | 201 |
| **Total** | **191,086** |

> **Count verification note:** The total of 191,086 is the arithmetic sum of the currently reported DW and MART counts. It has not yet been independently confirmed by a single aggregate-count query in Snowflake. Treat it as a calculated total until that query is run.

---

## Data validation

The validation suite has been executed against the current Snowflake data. The relationship and coverage checks listed below completed with **zero errors / zero unmatched records** in the latest validation run.

| Validation | What it checks | Latest result |
|---|---|---|
| Table row counts | Number of rows in DW and MART tables. | Executed |
| Empty tables | Tables with zero rows after loading. | Executed |
| ED case keys | Total, null, and distinct `CASE_KEY` counts. | Executed |
| OPD interval IDs | Total, null, and distinct `STAGE_INTERVAL_ID` counts. | Executed |
| Laboratory interval IDs | Total, null, and distinct `LAB_INTERVAL_ID` counts. | Executed |
| Duplicate interval IDs | Repeated OPD or laboratory surrogate IDs. | Executed |
| ED source matching | ED `SOURCE_SYSTEM` values matched to `DIM_SOURCE`. | 0 unmatched records |
| OPD source matching | OPD source-system values matched to `DIM_SOURCE`. | 0 unmatched records |
| Laboratory source matching | Laboratory source-system values matched to `DIM_SOURCE`. | 0 unmatched records |
| Date dimension coverage | Fact-table dates matched to the date dimension. | 0 unmatched records |
| Hour dimension coverage | Fact-table hours matched to the hour dimension. | 0 unmatched records |
| Required-field checks | Null checks for important fact-table fields. | Executed |
| Schema inspection | Table and column names, data types, and nullability. | Executed |

> **Validation scope:** The zero-error result refers to the relationship and date/hour coverage checks performed on the current loaded data. These results should be rerun after every full refresh.

> **Key-constraint note:** The current SQL performs key and relationship validation queries, but the supplied table definitions do not declare explicit primary-key or foreign-key constraints. The validation queries should not be interpreted as proof that database constraints have been enforced.

---

## Running the SQL

### Prerequisites

Before running the scripts, make sure that:

1. You have access to the Snowflake account and an appropriate role.
2. The Azure container and curated Parquet folders listed above exist.
3. You have the correct Azure tenant ID and exact case-sensitive curated folder path.
4. The executing role has the required privileges to create/use the database, schemas, storage integration, stage, file format, sequences, and tables.

Run `00_azure_setup_template.sql` first to create/configure the Storage Integration, Parquet file format, and external stage. Then run `02_create_load_validate.sql`.

### Execution

1. Open a Snowflake SQL Worksheet.
2. Select a role with the required permissions (the supplied script starts with `USE ROLE ACCOUNTADMIN`).
3. Replace `<AZURE_TENANT_ID>` in `00_azure_setup_template.sql` and confirm the Azure path casing.
4. Run `00_azure_setup_template.sql` once, and complete any Azure consent/authorization step required by the integration.
5. Confirm that the Azure stage can list the expected Parquet files.
6. Run `02_create_load_validate.sql` to create tables, load data, populate dimensions, and run validation queries.
7. Review the validation results.

The SQL uses `CREATE ... IF NOT EXISTS` for database, schema, and table creation. Loading statements use `TRUNCATE` followed by `COPY INTO`, so they replace the existing contents of their target tables.

---

## Important implementation notes

- The SQL expects the curated datasets to be prepared and stored in Azure before loading.
- The Azure Storage Integration, external stage, and Parquet file format are created by `00_azure_setup_template.sql`; the main loading script references them.
- `DIM_DATE` is populated from OPD and laboratory `START_DATE` values, and `DIM_HOUR` is populated with all 24 hours (0–23).
- OPD and laboratory interval IDs are generated only when the loaded ID is `NULL`.
- The SQL uses `MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE`, so Parquet field names are matched to target columns without case sensitivity.
- `ON_ERROR = ABORT_STATEMENT` stops a load statement when Snowflake encounters a loading error.
- `TRUNCATE` and `FORCE = TRUE` make the loading process a full refresh rather than an incremental merge.
- The KPI tables are loaded from curated Parquet folders; their KPI calculations are not defined in this Snowflake loading script.
- The current validation run reported zero errors for the ED, OPD, and laboratory source relationships and for date/hour dimension coverage. Rerun these checks after each full refresh.

---

## Technologies

- **Snowflake SQL** – database, schemas, warehouse tables, sequences, loading, and validation.
- **Microsoft Azure Storage** – storage location for curated Parquet files.
- **Snowflake Storage Integration** – secure Snowflake access to Azure storage.
- **Parquet** – columnar file format used for curated datasets and KPI outputs.

---

## Project

**Healthcare Friction Observatory**

The Snowflake layer provides a structured analytical foundation for studying healthcare service friction, including patient waiting times, ED early departures, OPD journey-stage intervals, and laboratory activity durations. It brings curated outputs from the upstream data pipeline into queryable warehouse and reporting tables.
