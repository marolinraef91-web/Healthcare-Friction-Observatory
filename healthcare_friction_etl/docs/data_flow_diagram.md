# Data Flow Diagram (DFD): Data Engineering & ETL

Diagrams are written in Mermaid and render directly on GitHub.

## Level 0: context

```mermaid
flowchart LR
    S1[Person 1<br/>Step 1 prepared tables] --> P((ETL pipeline))
    P --> D[Person 3<br/>Snowflake warehouse]
    P --> A[Persons 4 and 5<br/>analysis and simulation]
    P --> C[(Azure Storage)]
    C --> D
    P --> K[Data catalog<br/>docs/data_catalog.md]
```

## Level 1: inside the pipeline

```mermaid
flowchart TB
    subgraph RAW["Raw layer (bronze): data/raw, 8 files"]
        R1[nhamcs_visits]
        R2[mimic_demo_visits]
        R3[opd_events, opd_visits,<br/>opd_event_lineage]
        R4[pcr_processes, pcr_events,<br/>pcr_activity_intervals]
    end

    subgraph ETL["ETL scripts in src"]
        E1[etl_nhamcs.py]
        E2[etl_mimic.py]
        E3[etl_opd.py]
        E4[etl_pcr.py]
    end

    subgraph PROC["Processed layer (silver): data/processed, Parquet"]
        P1[nhamcs by survey_year]
        P2[mimic]
        P3[opd_events by activity,<br/>opd_visits, opd_event_lineage]
        P4[pcr_processes, pcr_events,<br/>pcr_activity_intervals by process_kind]
    end

    B[build_curated.py]

    subgraph CUR["Curated layer (gold): data/curated, 15 tables"]
        C1[3 fact tables]
        C2[10 KPI tables]
        C3[dim_source,<br/>question_coverage]
    end

    R1 --> E1 --> P1
    R2 --> E2 --> P2
    R3 --> E3 --> P3
    R4 --> E4 --> P4
    P1 & P2 & P3 & P4 --> B
    B --> C1 & C2 & C3

    CAT[build_catalog.py] -.->|reads| RAW & PROC & CUR
    CAT --> DOC[docs/data_catalog.md and .json]

    UP[upload_azure.py] -.->|reads| RAW & PROC & CUR
    UP --> AZ[(Azure Storage container<br/>healthcare-friction)]
```

## Processes and data stores

| Id | Process | Input | Output | Quality gate |
|---|---|---|---|---|
| 1 | `etl_nhamcs.py` | Raw NHAMCS table | `processed/nhamcs` | Row count, duplicate keys, Step 1 cross-check |
| 2 | `etl_mimic.py` | Raw MIMIC table | `processed/mimic` | Row count, exit after entry |
| 3 | `etl_opd.py` | 3 raw OPD tables | `processed/opd_*` | Row counts, end status, Step 1 cross-check |
| 4 | `etl_pcr.py` | 3 raw PCR tables | `processed/pcr_*` | Row counts, timestamp parsing |
| 5 | `build_curated.py` | All processed tables | 15 curated tables | Step 1 summary match |
| 6 | `build_catalog.py` | All three layers | Catalog (md and json) | Row counts Raw = Processed |
| 7 | `upload_azure.py` | All three layers | Azure container (40 files) | Dry run, no duplicates |

Every ETL script stops with an error if a quality gate fails, before anything is
written. No cross-source patient join is made.
