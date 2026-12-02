# Database Design Documentation

## Healthcare Friction Observatory

### 1. Database Overview

The Snowflake database used by this project is `HEALTHCARE_FRICTION_DB`.
It is organized into three schemas: `STAGING`, `DW`, and `MART`.

### 2. Database Schemas

  -----------------------------------------------------------------------
  Schema                              Purpose
  ----------------------------------- -----------------------------------
  `STAGING`                           Holds the Parquet file format and
                                      external stage used to access
                                      curated files stored in Azure Blob
                                      Storage.

  `DW`                                Contains the dimensional warehouse
                                      layer: fact tables and dimension
                                      tables.

  `MART`                              Contains prepared KPI tables and
                                      the question coverage table for
                                      reporting and analysis.
  -----------------------------------------------------------------------

### 3. Data Warehouse Layer (`DW`)

#### Fact Tables

  -----------------------------------------------------------------------
  Table                               Description
  ----------------------------------- -----------------------------------
  `FACT_ED_VISITS`                    Stores Emergency Department
                                      visit-level information, including
                                      waiting-time measures, visit
                                      duration, early departure, age,
                                      triage, and arrival hour.

  `FACT_OPD_STAGE_INTERVALS`          Stores outpatient journey-stage
                                      intervals, including stage, start
                                      date/time, elapsed minutes, and
                                      related case, patient, test, and
                                      resource identifiers.

  `FACT_LAB_ACTIVITY_INTERVALS`       Stores laboratory process/activity
                                      intervals, including activity type,
                                      whether it is a waiting activity,
                                      start date/time, and elapsed
                                      minutes.
  -----------------------------------------------------------------------

#### Dimension Tables

  -----------------------------------------------------------------------
  Table                               Description
  ----------------------------------- -----------------------------------
  `DIM_SOURCE`                        Describes source systems, their
                                      nature, row unit, time coverage,
                                      supported questions, and
                                      limitations.

  `DIM_DATE`                          Provides calendar attributes such
                                      as year, quarter, month, day,
                                      weekday, and weekend indicator.

  `DIM_HOUR`                          Provides hour-of-day labels and
                                      day-period groupings.
  -----------------------------------------------------------------------

### 4. Reporting Layer (`MART`)

The `MART` schema contains ten KPI tables and one question coverage
table:

-   `KPI_EARLY_DEPARTURE_BY_SOURCE`
-   `KPI_ED_BY_ARRIVAL_HOUR`
-   `KPI_ED_BY_TRIAGE`
-   `KPI_ED_BY_YEAR`
-   `KPI_LAB_ACTIVITY`
-   `KPI_LAB_WAIT_BY_HOUR`
-   `KPI_OPD_COVERAGE`
-   `KPI_OPD_LAB_TESTS`
-   `KPI_OPD_STAGE_BY_HOUR`
-   `KPI_OPD_STAGE_INTERVALS`
-   `QUESTION_COVERAGE`

These tables store prepared analytical outputs such as visit counts,
percentages, medians, means, percentiles, maximum durations, and
coverage indicators, depending on the table.

### 5. Data Loading and Azure Integration

The project uses an external Snowflake stage to access curated Parquet
files in Azure Blob Storage. The setup script creates/configures the
Azure storage integration, Parquet file format, and external stage. The
main SQL script loads the curated files into the warehouse and mart
tables using `COPY INTO` with column-name matching.

The supplied loading script uses `TRUNCATE TABLE` before loading and
`FORCE = TRUE` in the `COPY INTO` commands. Therefore, the documented
process is a full refresh rather than an incremental load.

### 6. Identifier Handling

-   `STAGE_INTERVAL_ID` in `FACT_OPD_STAGE_INTERVALS` is populated from
    a Snowflake sequence when the loaded value is `NULL`.
-   `LAB_INTERVAL_ID` in `FACT_LAB_ACTIVITY_INTERVALS` is populated from
    a Snowflake sequence when the loaded value is `NULL`.
-   The script assigns `SOURCE_SYSTEM = 'opd'` to OPD rows only when
    `SOURCE_SYSTEM` is `NULL`.
-   The script assigns `SOURCE_SYSTEM = 'pcr'` to laboratory rows only
    when `SOURCE_SYSTEM` is `NULL`.
-   Existing non-`NULL` source-system values are not overwritten by
    these updates.

### 7. Keys and Relationships

The supplied `CREATE TABLE` statements do not declare `PRIMARY KEY` or
`FOREIGN KEY` constraints. Some columns are treated as candidate
identifiers in the project SQL and documentation, but they should not be
described as enforced database constraints.

Candidate identifiers visible in the supplied definitions include: -
`CASE_KEY` in `FACT_ED_VISITS` - `STAGE_INTERVAL_ID` in
`FACT_OPD_STAGE_INTERVALS` - `LAB_INTERVAL_ID` in
`FACT_LAB_ACTIVITY_INTERVALS` - `SOURCE_SYSTEM` in `DIM_SOURCE` -
`DATE_KEY` in `DIM_DATE`

The SQL includes validation queries for identifier uniqueness and
selected source relationships. These checks provide validation evidence;
they do not create enforced constraints.

### 8. KPI Data Preparation

The supplied Snowflake SQL creates the KPI tables and loads their data
from curated Parquet folders in Azure. The KPI calculation logic itself
is not defined in the supplied Snowflake loading script. Therefore, this
document describes the KPI tables as prepared analytical outputs and
does not claim that the Snowflake script calculates the KPI metrics.

### 9. Validation

The main SQL script includes checks for: - Table row counts and empty
tables. - Null and distinct identifier counts in the fact tables. -
Duplicate values for selected interval identifiers. - Source-system
values that do not match `DIM_SOURCE` for the ED fact table. - Table
structures and column metadata.

Actual validation outcomes should be evidenced using screenshots or
query results from the team's Snowflake environment.

### 10. Important Documentation Note

This document is based on the supplied Snowflake SQL table definitions
and loading statements. It documents the intended schema and script
behavior; it does not independently verify the live Snowflake database,
actual row counts, Azure permissions, or successful execution.
