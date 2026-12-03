# Healthcare Friction Observatory: Project-Level Diagrams

Use Case, Sequence and Activity diagrams for the whole project (all six parts).
They show the intended flow between the parts. Details inside Persons 3 to 6 are
at a general level and should be refined by their owners when their work is done.
For the data pipeline in detail see `uml_diagrams.md` and `data_flow_diagram.md`.

Diagrams are written in Mermaid and render on GitHub. Mermaid has no dedicated use
case diagram, so it is drawn as a flowchart with actors and ovals.

## 1. Use Case Diagram

```mermaid
flowchart LR
    HM[Hospital management]
    DC[Data collector<br/>Person 1]
    DE[Data engineer<br/>Person 2]
    DB[Database engineer<br/>Person 3]
    AN[Data analyst<br/>Person 4]
    SM[Simulation developer<br/>Person 5]
    BI[BI developer<br/>Person 6]
    RV[Reviewer]

    subgraph SYS["Healthcare Friction Observatory"]
        U1([Collect and profile data sources])
        U2([Document data quality])
        U3([Clean data and build layers])
        U4([Store data in the cloud])
        U5([Design and load the warehouse])
        U6([Calculate waiting-time KPIs])
        U7([Find bottlenecks])
        U8([Simulate improvement scenarios])
        U9([Build the dashboard])
        U10([View KPIs and scenarios])
        U11([Review and merge work])
    end

    DC --- U1
    DC --- U2
    DE --- U3
    DE --- U4
    DB --- U5
    AN --- U6
    AN --- U7
    SM --- U8
    BI --- U9
    HM --- U10
    RV --- U11
```

| Actor | Use cases | Result |
|---|---|---|
| Data collector (Person 1) | Collect and profile data sources, document data quality | Notebooks, Data Dictionary, Data Quality Report |
| Data engineer (Person 2) | Clean data and build layers, store data in the cloud | Processed and curated tables, cloud storage, catalog |
| Database engineer (Person 3) | Design and load the warehouse | ERD, SQL scripts, Snowflake warehouse |
| Data analyst (Person 4) | Calculate waiting-time KPIs, find bottlenecks | Analysis notebook, KPI results |
| Simulation developer (Person 5) | Simulate improvement scenarios | Simulation code, scenario comparison |
| BI developer (Person 6) | Build the dashboard | Power BI dashboard, integration |
| Hospital management | View KPIs and scenarios | Decisions on where to improve |
| Reviewer | Review and merge work | Pull requests merged into `main` |

## 2. Sequence Diagram

```mermaid
sequenceDiagram
    actor DC as Person 1 (collection)
    participant SRC as Data sources
    participant ETL as Person 2 (ETL pipeline)
    participant CS as Cloud storage (Azure)
    participant WH as Person 3 (Snowflake)
    participant AN as Person 4 (analysis)
    participant SIM as Person 5 (simulation)
    participant BI as Person 6 (Power BI)
    actor HM as Hospital management

    DC->>SRC: download and inspect 4 sources
    SRC-->>DC: raw tables
    DC->>ETL: prepared tables, dictionary, quality report

    ETL->>ETL: clean, flag, build Processed and Curated
    ETL->>CS: upload raw, processed, curated
    ETL->>ETL: generate data catalog

    CS->>WH: load curated tables
    WH->>WH: create schemas, fact and dimension tables
    WH->>WH: validation queries

    WH->>AN: curated data for analysis
    AN->>AN: waiting times, patient journey, bottlenecks
    AN-->>BI: KPI results
    AN-->>SIM: observed distributions

    SIM->>SIM: run baseline and scenarios
    SIM-->>BI: scenario comparison

    BI->>BI: connect data, build pages, test integration
    BI-->>HM: interactive dashboard
    HM-->>BI: feedback
```

Note: Persons 4 and 5 can start from `data/curated` in the repository without
waiting for the warehouse.

## 3. Activity Diagram

```mermaid
flowchart TD
    S([Start]) --> A[Collect four data sources]
    A --> B[Profile: rows, columns, types,<br/>missing values, duplicates]
    B --> C[Write Data Dictionary and Quality Report]
    C --> D[Clean and transform: sentinel codes to null,<br/>flags, types]
    D --> E{Quality checks pass?}
    E -- No --> D2[Fix the cause and rerun]
    D2 --> D
    E -- Yes --> F[Write Processed layer]
    F --> G[Build Curated layer: facts and KPI tables]
    G --> H[Upload layers to cloud storage<br/>and generate data catalog]
    H --> I[Design ERD, fact and dimension tables]
    I --> J[Load curated data into Snowflake]
    J --> K{Row counts match the catalog?}
    K -- No --> J2[Investigate and reload]
    J2 --> J
    K -- Yes --> L[Analyse waiting time and patient journey]
    L --> M[Identify bottlenecks and KPIs]
    M --> N[Simulate scenarios, compare before and after]
    N --> O[Build Power BI dashboard]
    O --> P{Integration test passes?}
    P -- No --> O2[Fix data connection or visuals]
    O2 --> O
    P -- Yes --> Q[Present results and recommendations]
    Q --> X([End])
```

## 4. Status

| Part | Status (3 December 2026) |
|---|---|
| Person 1: Data Collection & Exploration | Done |
| Person 2: Data Engineering & ETL | Done |
| Person 3: Database & Snowflake | Delivered (SQL load script and ERD) |
| Person 4: Data Analytics & KPIs | Fixed version prepared; Snowflake cross-check pending |
| Person 5: Simulation & What-if | Delivered (synthetic assumptions) |
| Person 6: Power BI Dashboard & Integration | Not received yet |

Update this table, and the details of Persons 3 to 6 in the diagrams, when their
work is delivered.
