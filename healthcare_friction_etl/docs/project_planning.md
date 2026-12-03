# Healthcare Friction Observatory: Project Planning

Project Proposal, Project Plan and Project KPIs. Prepared on 2 December 2026.
Task assignment, risk assessment, requirements and the problem statement are in
`project_documentation.md`.

---

## 1. Project Proposal

### 1.1 Overview

The Healthcare Friction Observatory studies where patients lose time in a hospital
and what could be changed. It brings four real data sources (CDC NHAMCS 2019-2022,
MIMIC-IV-ED demo, HospitalOPD v1, PCR Lab Data) through a data pipeline into cloud
storage and a data warehouse, calculates waiting-time indicators, tests improvement
scenarios with a simulation, and presents the results in an interactive dashboard.

The project looks at **operational efficiency and the patient journey**. It does
not diagnose diseases or evaluate treatments.

### 1.2 Objectives

1. Collect and document four real hospital data sources and their quality.
2. Build a repeatable, tested pipeline: Raw, Processed and Curated layers.
3. Store the data in cloud storage and load it into a warehouse.
4. Measure waiting time, length of stay, bottlenecks and early departures.
5. Test improvement scenarios (more staff, different appointment spread) with a
   simulation whose assumptions are stated.
6. Present the findings in an interactive dashboard.

### 1.3 Scope

| In scope | Out of scope |
|---|---|
| Waiting time before first provider contact (emergency) | Diagnosis and treatment decisions |
| Outpatient stage intervals and laboratory workflow delays | Linking records of the same patient across sources |
| Early departures from the emergency department | Real-time or production deployment |
| Simulation of staffing and scheduling scenarios | National waiting-time rates (samples are unweighted descriptions) |

Questions 2 (department with the longest wait), 5 (staff or equipment adequacy)
and 6 (effect of adding staff or equipment) cannot be established from the data;
question 6 is addressed only by a labelled simulation. See the question table in
`README.md`.

### 1.4 Deliverables

| Part | Deliverables |
|---|---|
| 1. Data Collection & Exploration | Notebooks, Data Dictionary, Data Quality Report |
| 2. Data Engineering & ETL | ETL code, layer structure, cloud storage, data catalog, tests, documentation |
| 3. Database & Snowflake | ERD, SQL scripts, Snowflake warehouse |
| 4. Data Analytics & KPIs | Analysis notebook, SQL queries, KPI results |
| 5. Simulation & What-if | Simulation code, scenario comparison, results |
| 6. Power BI Dashboard & Integration | Dashboard, integration test, screenshots |
| Whole project | Documentation, diagrams, test plan, user manual, final presentation |

### 1.5 Assumptions and constraints

- The four sources are different populations and are kept separate; no patient
  join across them.
- Public or de-identified data only.
- The cloud account is an Azure for Students subscription with restricted regions
  and services, so Azure Storage replaced AWS S3, and a Python data catalog
  replaced AWS Glue.
- Fixed course deadlines (section 2).
- A team of six; each person owns one part and works on a feature branch.

### 1.6 Success criteria

See the project KPIs in section 3.

---

## 2. Project Plan

### 2.1 Milestones (DEPI schedule)

| Milestone | Due date |
|---|---|
| Project Planning, Literature Review, Requirements Gathering | 16 October 2026 |
| System Analysis & Design | 6 November 2026 |
| Implementation (source code and execution) | 30 November 2026 |
| Final Presentation, Testing and Reports | 4 December 2026 |

### 2.2 Timeline

Completed work is shown as milestones on the dates it was finished. The remaining
work is a proposed schedule for the last days before delivery.

```mermaid
gantt
    title Healthcare Friction Observatory timeline
    dateFormat YYYY-MM-DD
    axisFormat %d %b

    section DEPI deadlines
    Planning, literature review, requirements due   :milestone, d1, 2026-10-16, 0d
    System analysis and design due                  :milestone, d2, 2026-11-06, 0d
    Implementation due                              :milestone, d3, 2026-11-30, 0d
    Final presentation, testing and reports due     :milestone, d4, 2026-12-04, 0d

    section Completed
    ETL pipeline and curated tables complete        :milestone, c1, 2026-11-21, 0d
    Data uploaded to Azure Storage                  :milestone, c2, 2026-11-28, 0d
    Pipeline documentation and diagrams on GitHub   :milestone, c3, 2026-12-02, 0d

    section Remaining (proposed)
    Warehouse and ERD, Person 3 (delivered)         :done, r1, 2026-12-02, 1d
    Analysis and KPIs, Person 4 (fixes open)        :active, r2, 2026-12-02, 2d
    Simulation, Person 5 (delivered)                :done, r3, 2026-12-02, 1d
    Dashboard and integration, Person 6             :r4, 2026-12-03, 2d
    Final presentation, user manual, status update  :crit, r5, 2026-12-03, 2d
```

Persons 4 and 5 start from `data/curated` in the repository and do not wait for
the warehouse. Person 6 connects to the warehouse or to the curated and result
tables.

### 2.3 Resource allocation

| Resource | Use |
|---|---|
| Six team members | One part each, see `project_documentation.md` |
| GitHub private repository | Code, data (`raw`, `curated`), documents, pull requests |
| Azure for Students | Storage account `depiproject4`, container `healthcare-friction` |
| Snowflake account | Data warehouse (Person 3) |
| Power BI Desktop | Dashboard (Person 6) |
| Python 3.13, pandas, PyArrow, pytest, SimPy, Matplotlib | Pipeline, analysis, simulation |

### 2.4 Dependencies

| Task | Needs |
|---|---|
| Person 2 (ETL) | Person 1's prepared tables |
| Person 3 (warehouse) | Person 2's curated tables in cloud storage |
| Person 4 (analysis) | Person 2's curated tables |
| Person 5 (simulation) | Person 2's curated tables and Person 4's observed distributions |
| Person 6 (dashboard) | Persons 3, 4 and 5 results |

---

## 3. Project KPIs

Indicators of whether the project succeeded, not of hospital performance.

| KPI | Target | Current value (2 December 2026) |
|---|---|---|
| Data sources processed | 4 of 4 | 4 of 4 |
| Raw tables cleaned and loaded to Processed | 8 of 8 | 8 of 8 |
| Rows lost in cleaning | 0 | 0 (Raw and Processed both 763,934 rows) |
| Curated tables built | 15 | 15 |
| Automated tests passing | 100% | 34 of 34 |
| Pipeline run time (laptop) | Under 1 minute | About 6 seconds |
| Re-run creates duplicates | Never | Never (target folder is wiped first) |
| Files uploaded to cloud storage | 40 | 40 |
| Secrets committed to the repository | 0 | 0 |
| Parts delivered | 6 of 6 | 5 delivered (Persons 1 to 5), Person 6 pending; Persons 3 and 4 have open fixes |
| Guideline deliverables covered | All applicable | See `project_documentation.md` and this file; ERD, wireframes and presentation pending; user manual in `user_manual.md` |
| Project questions answered or honestly marked not established | 6 of 6 | 6 of 6 (3 supported or partial, 3 marked not established) |
| Work delivered by the final deadline | 4 December 2026 | In progress |

Table values come from the pipeline runs, the data catalog and the test results
recorded in the repository. Update the "Parts delivered" and "Work delivered"
rows when the remaining parts are submitted.
