# Healthcare Friction Observatory: Architecture Diagrams (Project Level)

DFD, Component, Deployment and State diagrams, plus the technology stack, for the
whole project. They show the intended structure across all six parts. Parts that
are still in progress (Persons 3 to 6) are drawn at a general level and should be
refined by their owners when their work is delivered. Pipeline-level versions are
in `data_flow_diagram.md`, `deployment_diagram.md` and `uml_diagrams.md`. Use Case,
Sequence and Activity diagrams are in `project_uml_diagrams.md`.

Diagrams are written in Mermaid and render directly on GitHub.

## 1. Software Architecture

Layered data architecture: collection, storage, warehouse, analytics and
presentation.

```mermaid
flowchart LR
    subgraph L1["1. Sources"]
        S1[CDC NHAMCS]
        S2[MIMIC-IV-ED demo]
        S3[HospitalOPD]
        S4[PCR Lab Data]
    end
    subgraph L2["2. Collection and exploration"]
        C1[Notebooks, Data Dictionary,<br/>Quality Report]
    end
    subgraph L3["3. Data engineering"]
        E1[ETL scripts<br/>Raw, Processed, Curated]
        E2[Data catalog]
    end
    subgraph L4["4. Storage"]
        ST[(Cloud storage<br/>Azure Data Lake Gen2)]
    end
    subgraph L5["5. Warehouse"]
        W[(Snowflake<br/>fact and dimension tables)]
    end
    subgraph L6["6. Analytics"]
        A1[KPI analysis]
        A2[Simulation and what-if]
    end
    subgraph L7["7. Presentation"]
        P[Power BI dashboard]
    end

    S1 & S2 & S3 & S4 --> C1 --> E1
    E1 --> E2
    E1 --> ST --> W
    W --> A1
    W --> A2
    A1 --> P
    A2 --> P
```

Architecture style: batch ELT pipeline over a layered data lake and a warehouse,
with files in Parquet and the code in Python modules. There is no application
server or API.

## 2. Data Flow Diagram

### Level 0: context

```mermaid
flowchart LR
    SRC[External data sources<br/>CDC, MIMIC, HospitalOPD, PCR] --> SYS((Healthcare Friction<br/>Observatory))
    SYS --> HM[Hospital management<br/>KPIs, bottlenecks,<br/>scenario results]
    TEAM[Project team] --> SYS
```

### Level 1: main processes

```mermaid
flowchart TB
    SRC[Data sources] --> P1((1. Collect and<br/>explore))
    P1 --> D1[(Prepared tables,<br/>dictionary, quality report)]
    D1 --> P2((2. Clean and<br/>transform))
    P2 --> D2[(Raw, Processed,<br/>Curated layers)]
    D2 --> P3((3. Store in<br/>the cloud))
    P3 --> D3[(Cloud storage)]
    D3 --> P4((4. Load and<br/>model))
    P4 --> D4[(Snowflake<br/>warehouse)]
    D4 --> P5((5. Analyse<br/>KPIs))
    D4 --> P6((6. Simulate<br/>scenarios))
    P5 --> D5[(KPI results)]
    P6 --> D6[(Scenario results)]
    D5 --> P7((7. Build<br/>dashboard))
    D6 --> P7
    P7 --> OUT[Dashboard for<br/>hospital management]
```

| Process | Owner | Input | Output |
|---|---|---|---|
| 1. Collect and explore | Person 1 | Public data sources | Prepared tables, Data Dictionary, Quality Report |
| 2. Clean and transform | Person 2 | Prepared tables | Raw, Processed, Curated layers |
| 3. Store in the cloud | Person 2 | All three layers | Files in the cloud container and a data catalog |
| 4. Load and model | Person 3 | Curated tables | Warehouse with fact and dimension tables |
| 5. Analyse KPIs | Person 4 | Warehouse or curated tables | KPI results, bottlenecks |
| 6. Simulate scenarios | Person 5 | Observed waiting and service times | Scenario comparison |
| 7. Build dashboard | Person 6 | KPI and scenario results | Interactive dashboard |

## 3. Component Diagram

```mermaid
flowchart TB
    subgraph REPO["GitHub repository: Healthcare-Friction-Observatory"]
        direction TB
        NB[Exploration notebooks<br/>Person 1]
        PIPE[Pipeline code src/<br/>Person 2]
        DATA[(data/raw and data/curated)]
        DOCS[docs/<br/>catalog, plans, diagrams]
        SQL[SQL scripts and ERD<br/>Person 3]
        ANA[Analysis notebook<br/>Person 4]
        SIMC[Simulation code<br/>Person 5]
        PBIX[Power BI file<br/>Person 6]
    end

    CLOUD[(Cloud storage)]
    WH[(Snowflake)]
    DASH[Power BI report]

    NB --> PIPE
    PIPE --> DATA
    PIPE --> CLOUD
    PIPE --> DOCS
    CLOUD --> WH
    SQL --> WH
    WH --> ANA
    DATA -.alternative source.-> ANA
    DATA -.alternative source.-> SIMC
    WH --> PBIX
    ANA --> PBIX
    SIMC --> PBIX
    PBIX --> DASH
```

| Component | Depends on | Provides |
|---|---|---|
| Exploration notebooks | Data sources | Understanding of the data, dictionary, quality report |
| Pipeline code | Prepared tables | Processed and Curated tables, catalog, cloud upload |
| Cloud storage | Pipeline | Shared copy of the three layers |
| Snowflake | Cloud storage or curated files, SQL scripts | Queryable warehouse |
| Analysis notebook | Warehouse or curated tables | KPI results |
| Simulation code | Observed distributions | Scenario results |
| Power BI report | Warehouse, KPI and scenario results | Dashboard |

## 4. Deployment Diagram

```mermaid
flowchart LR
    subgraph DEV["Team members' machines"]
        LP[Python, Jupyter or Colab,<br/>GitHub Desktop]
        PBD[Power BI Desktop]
    end

    subgraph GH["GitHub: private repository"]
        MAIN[main]
        BR[feature branches]
        BR -->|pull request| MAIN
    end

    subgraph AZ["Azure for Students"]
        ST[Storage account<br/>container healthcare-friction]
    end

    SN[(Snowflake account)]
    PBS[Power BI Service<br/>or published file]

    LP -->|git push| BR
    MAIN -->|clone| LP
    LP -->|upload script| ST
    ST -->|external stage, storage integration| SN
    SN -->|connection| PBD
    PBD -->|publish or share file| PBS
```

| Node | Role |
|---|---|
| Team machines | Where code runs and where Power BI Desktop builds the dashboard |
| GitHub | Source control and documents, one feature branch per person, merged by pull request |
| Azure Storage | Cloud copy of Raw, Processed and Curated (40 files) |
| Snowflake | Data warehouse that loads from the cloud container |
| Power BI | Dashboard, shared as a file or published |

The original plan used AWS S3 and Glue. Azure Storage replaced S3 because the team
had an Azure for Students subscription; Glue's role is covered by the Python data
catalog.

## 5. State Diagram: life of a dataset

```mermaid
stateDiagram-v2
    [*] --> Collected
    Collected --> Profiled : explored and documented
    Profiled --> Cleaned : ETL
    Cleaned --> Rejected : a quality check fails
    Rejected --> Cleaned : cause fixed, rerun
    Cleaned --> Curated : curated tables built
    Curated --> Stored : uploaded to the cloud
    Stored --> Loaded : loaded into the warehouse
    Loaded --> Analysed : KPIs and simulation
    Analysed --> Published : shown in the dashboard
    Published --> [*]
```

## 6. Class Diagram

Not applicable. The project is a data pipeline and analysis workflow written as
Python scripts and notebooks, and it has no object-oriented application to model.
The data structures are described by the ERD (Person 3) and by
`docs/data_catalog.md`.

## 7. Technology Stack

| Part | Technology |
|---|---|
| Data collection and exploration | Python, pandas, NumPy, Google Colab |
| Data engineering | Python, pandas, PyArrow (Parquet), pytest |
| Cloud storage | Azure Data Lake Storage Gen2 (replaces AWS S3) |
| Catalog | Python script (replaces AWS Glue Crawler and Data Catalog) |
| Warehouse | Snowflake, SQL |
| Analytics | Python, pandas, SQL, Matplotlib |
| Simulation | Python, SimPy, pandas, Matplotlib |
| Dashboard | Power BI, Power Query, DAX |
| Collaboration | Git, GitHub, GitHub Desktop, Markdown, Mermaid |

## 8. Status

Persons 1 and 2: done. Persons 3, 4 and 5: delivered (see `bug_report.md` for
open fixes). Person 6: not received yet (3 December 2026). Update this file when their work is delivered.
