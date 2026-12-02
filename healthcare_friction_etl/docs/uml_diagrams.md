# UML and Architecture Diagrams: Data Engineering & ETL

Diagrams are written in Mermaid and render directly on GitHub. They describe the
data pipeline (Person 2's part). Mermaid has no dedicated use case diagram, so the
use case diagram is drawn as a flowchart with actors and ovals.

## 1. Use Case Diagram

```mermaid
flowchart LR
    DE[Data engineer]
    TM[Team member<br/>Persons 3 to 6]
    RV[Reviewer]

    subgraph SYS["Data pipeline system"]
        U1([Run the full pipeline])
        U2([Run one ETL step])
        U3([Run tests])
        U4([Generate data catalog])
        U5([Upload layers to Azure])
        U6([Read curated tables])
        U7([Read catalog and documentation])
        U8([Review code and results])
    end

    DE --- U1
    DE --- U2
    DE --- U3
    DE --- U4
    DE --- U5
    TM --- U6
    TM --- U7
    RV --- U3
    RV --- U7
    RV --- U8
```

| Use case | Actor | Description |
|---|---|---|
| Run the full pipeline | Data engineer | `run_pipeline.py` builds Processed then Curated from Raw |
| Run one ETL step | Data engineer | Run `etl_nhamcs.py`, `etl_mimic.py`, `etl_opd.py`, `etl_pcr.py` or `build_curated.py` alone |
| Run tests | Data engineer, reviewer | `pytest` runs 34 tests |
| Generate data catalog | Data engineer | `build_catalog.py` writes `docs/data_catalog.md` and `.json` |
| Upload layers to Azure | Data engineer | `upload_azure.py` uploads 40 files, replacing the old copy |
| Read curated tables | Team member | Load Parquet from `data/curated` or the Azure container |
| Read catalog and documentation | Team member, reviewer | README, data catalog, test plan, bug report |
| Review code and results | Reviewer | Pull requests and merge into `main` |

## 2. Sequence Diagram: full run and upload

```mermaid
sequenceDiagram
    actor E as Data engineer
    participant RP as run_pipeline.py
    participant ETL as etl_*.py scripts
    participant BC as build_curated.py
    participant CAT as build_catalog.py
    participant UP as upload_azure.py
    participant AZ as Azure Storage

    E->>RP: run
    loop nhamcs, mimic, opd, pcr
        RP->>ETL: run one script
        ETL->>ETL: read data/raw, clean, run quality checks
        alt a check fails
            ETL-->>RP: error, nothing written
            RP-->>E: stop with message
        else all checks pass
            ETL->>ETL: wipe target folder, write Parquet to data/processed
            ETL-->>RP: done, row count
        end
    end
    RP->>BC: build curated
    BC->>BC: read processed, build 15 tables
    BC-->>RP: done
    RP-->>E: timings, about 6 seconds

    E->>CAT: run
    CAT-->>E: docs/data_catalog.md and .json

    E->>UP: run with container name
    UP->>AZ: list and delete old blobs, deepest folders first
    UP->>AZ: upload raw, processed, curated
    AZ-->>UP: ok
    UP-->>E: 40 files uploaded
```

## 3. Activity Diagram: one ETL script

```mermaid
flowchart TD
    S([Start]) --> A[Read table from data/raw]
    A --> B[Rename columns to snake_case, set types]
    B --> C[Turn sentinel codes -9, -8, -7 into null<br/>and keep a status column]
    C --> D[Compute derived columns and flags]
    D --> E{Quality checks pass?<br/>row count, duplicate keys,<br/>Step 1 cross-check}
    E -- No --> F[Print problems and stop with error]
    F --> X([End: nothing written])
    E -- Yes --> G[Delete old target folder]
    G --> H[Write Parquet to data/processed]
    H --> I[Print row count]
    I --> Y([End])
```

## 4. State Diagram: pipeline run

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Reading_raw : run_pipeline
    Reading_raw --> Cleaning : files found
    Reading_raw --> Failed : files missing
    Cleaning --> Checking
    Checking --> Writing_processed : all checks pass
    Checking --> Failed : a check fails
    Writing_processed --> Building_curated : all four sources done
    Building_curated --> Completed : 15 tables written
    Failed --> Idle : fix the cause and rerun
    Completed --> Idle : rerun replaces old output
    Completed --> [*]
```

## 5. Component Diagram

```mermaid
flowchart TB
    subgraph CODE["Python code: src/"]
        COM[common.py<br/>paths, null helper, Parquet writer, check stop]
        ETLS[etl_nhamcs, etl_mimic,<br/>etl_opd, etl_pcr]
        CUR[build_curated.py]
        RUN[run_pipeline.py]
        CATS[build_catalog.py]
        UPL[upload_azure.py]
        SQLG[make_synapse_sql.py]
    end

    subgraph STORE["Local data folders"]
        RAW[(raw)]
        PROC[(processed)]
        CURD[(curated)]
    end

    subgraph LIBS["Libraries"]
        PD[pandas]
        PA[pyarrow]
        AB[azure-storage-blob]
        PT[pytest]
    end

    CLOUD[(Azure Storage<br/>container healthcare-friction)]
    DOCS[docs/<br/>catalog, plan, reports]

    RUN --> ETLS
    RUN --> CUR
    ETLS --> COM
    CUR --> COM
    ETLS --> RAW
    ETLS --> PROC
    CUR --> PROC
    CUR --> CURD
    CATS --> RAW
    CATS --> PROC
    CATS --> CURD
    CATS --> DOCS
    UPL --> RAW
    UPL --> PROC
    UPL --> CURD
    UPL --> CLOUD
    SQLG --> DOCS
    ETLS -.uses.-> PD
    ETLS -.uses.-> PA
    UPL -.uses.-> AB
    CODE -.tested by.-> PT
```

## 6. Technology Stack

| Layer | Technology | Use |
|---|---|---|
| Language | Python 3.13 | All scripts |
| Data processing | pandas, NumPy | Cleaning and transformation |
| Storage format | Parquet via PyArrow | Typed, compressed, partitioned tables |
| Testing | pytest | 34 automated tests |
| Cloud storage | Azure Data Lake Storage Gen2 (S3 equivalent) | Raw, processed, curated layers |
| Cloud access | azure-storage-blob | Upload script |
| Catalog | `build_catalog.py` (Glue Crawler equivalent) | Tables, columns, types, row counts |
| Version control | Git, GitHub, GitHub Desktop | Branches and pull requests |
| Documentation | Markdown, Mermaid | README and docs |
| Downstream | Snowflake (Person 3), Power BI (Person 6) | Warehouse and dashboard |

Not used, and why: Hadoop, Spark and Airflow. The largest table has about 318,000
rows and the full pipeline runs in about 6 seconds on a laptop, so a distributed
engine or scheduler would add complexity without benefit.

## 7. Class Diagram

Not applicable. The pipeline is function-based (one module per source with plain
functions), so there are no classes to model.
