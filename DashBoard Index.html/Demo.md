# Healthcare Friction & Clinical Workflow Observatory

An interactive, single-file HTML dashboard that puts four views of healthcare "friction" side by side: **Emergency Department (ED) waits**, **Outpatient Department (OPD) stage intervals**, **Laboratory (LAB) activity intervals**, and **operational what-if simulation scenarios**.

No build step, no server, no external libraries: open `index.html` in a browser. Charts are hand-written inline SVG, so the page works offline.

![Overview](docs/screenshots/01-overview.png)

> **Read this first.** The simulation tab is built on **synthetic assumptions, not measured hospital data**. The ED, OPD and LAB sources are **not linked by patient**, so the tabs describe three separate systems and must not be added together or compared as one patient journey.

---

## Table of contents

1. [Features](#features)
2. [Quick start](#quick-start)
3. [Repository structure](#repository-structure)
4. [Dashboard tour](#dashboard-tour)
5. [Data sources and how they map to the page](#data-sources-and-how-they-map-to-the-page)
6. [Metric definitions and how to read them](#metric-definitions-and-how-to-read-them)
7. [Key figures shown in the dashboard](#key-figures-shown-in-the-dashboard)
8. [Interaction guide](#interaction-guide)
9. [Customizing the dashboard](#customizing-the-dashboard)
10. [Data-quality notes and known limitations](#data-quality-notes-and-known-limitations)
11. [Deploying on GitHub Pages](#deploying-on-github-pages)
12. [ملخص بالعربي](#ملخص-بالعربي)

---

## Features

- **Five tabs:** Overview, ED waits, OPD stages, LAB activities, Simulation scenarios.
- **Interactive SVG charts** with tooltips on hover, touch and keyboard focus. Each tooltip gives exact values and units.
- **Linear / logarithmic axis** switch, so very small values (for example prescription intervals of 0 to 7 minutes next to a 488-minute lab mean) stay visible.
- **Filters and slicers:** ED grouping, mean / median switch, minimum record count, top-N, "explicit wait activities only" toggle, simulation metric selector and scenario checkboxes.
- **Light and dark themes**, following `prefers-color-scheme` with a manual toggle (◐ button).
- **English / Arabic (RTL) toggle.** Arabic coverage is partial; see [known limitations](#data-quality-notes-and-known-limitations).
- **Responsive layout** that adapts to phone, tablet and desktop widths.
- **Built-in caveats:** warning banners on tabs where a metric is easy to misread.
- **Self-contained:** data, styles, scripts and images are embedded in one file.

## Quick start

```bash
git clone <your-repo-url>
cd <your-repo>
# open index.html in any modern browser
```

Or serve it locally:

```bash
python -m http.server 8000
# then browse to http://localhost:8000
```

No installation or dependencies are required.

## Repository structure

```
.
├── index.html                 # the entire dashboard (data + CSS + JS + images)
├── README.md
└── docs/
    └── screenshots/           # images used in this README
```

The source CSV and Markdown files the numbers come from are listed in the page footer (see [Data sources](#data-sources-and-how-they-map-to-the-page)). They are not part of this folder; add them if you want the repository to be fully reproducible.

## Dashboard tour

### 1. Overview
Six KPI cards and a simulation headline.

| Card | What it shows |
|---|---|
| ED (NHAMCS) · median wait | Median minutes to first provider contact, over valid waits |
| ED (NHAMCS) · P90 wait | 90% of valid waits are at or below this value |
| ED (NHAMCS) · early departure | Percent of visits with an early-departure flag |
| OPD · lab stage | Median / P90 minutes of the OPD lab-stage interval |
| LAB · Wait for plate validation | Median / P90 minutes of the main explicit LAB wait activity |
| OPD · other stages | Upper bound of P90 across imaging, prescription and pharmacy |

Below the cards: the scenario with the lowest mean wait, the wait saved per patient with its 95% confidence interval, an overtime trade-off summary, and a reading note.

### 2. ED waits
Median and P90 wait by a selectable grouping: **survey year**, **triage group**, **arrival hour (0–23)** or **source system**. A detail table shows visits, valid waits, median and P90 wait, early-departure %, and median visit length. Grouping by triage adds a note that `unknown_or_blank` and `other_code_check_codebook` are data-quality groups, not triage levels.

![ED waits](docs/screenshots/02-ed-waits.png)

### 3. OPD stages
Mean versus median for each stage (`lab`, `imaging`, `prescription`, `pharmacy`), with a **skew indicator** (mean − median, in minutes) and an explanation of right-skewed distributions. A bar list and a detail table (count, mean, median) sit underneath.

![OPD stages](docs/screenshots/03-opd-stages.png)

### 4. LAB activities
Top activities by mean or median interval, with minimum-count and top-N filters. By default only **explicit wait activities** are shown (`Wait for plate validation`, `Wait for finished plate`, `Wait for sample delete`, `Wait for sample`). Untick the box to see all 26 activities, including system steps such as `timeout` and `Sleep`.

![LAB activities](docs/screenshots/04-lab-activities.png)

### 5. Simulation scenarios
Four scenarios compared on mean wait, P90 wait and other metrics, plus an overtime comparison against the baseline, wait saved with 95% confidence intervals, a dot plot of mean wait per replication, and a full scenario table.

| Scenario | Doctors |
|---|---|
| Baseline | 3 |
| Add one doctor | 4 |
| Redistribute appointments | 3 |
| Combined | 4 |

All scenarios use 120 patients per day, the `simpy` engine, and 100 paired replications.

![Simulation](docs/screenshots/05-simulation.png)

## Data sources and how they map to the page

The footer of the page lists the files the embedded `const D` object was built from.

| Source file | Embedded as (`D.*`) | Used in |
|---|---|---|
| `ed_by_year.csv` | `D.ed.year` (4 rows) | ED waits (group: year) |
| `ed_by_triage_group.csv` | `D.ed.triage` (8 rows) | ED waits (group: triage) |
| `ed_by_arrival_hour.csv` | `D.ed.hour` (24 rows) | ED waits (group: hour) |
| `ed_by_source.csv` | `D.ed.source` (2 rows: `nhamcs`, `mimic_demo`) | ED waits (group: source), Overview cards |
| `KPI_Results.csv` | `D.kpi` (4 rows) | KPI definitions for OPD and LAB |
| `opd_stage_summary.csv` | `D.opd` (4 stages), `D.opdp90` | OPD tab, Overview |
| `lab_activity_summary.csv` | `D.lab` (26 activities), `D.labp90`, `D.labw` | LAB tab, Overview |
| `Scenario_Comparison.csv` | `D.sc` (4 scenarios) | Simulation tab, Overview |
| `replications.csv` | `D.rep` (100 values of `mean_wait_min` per scenario) | Replication dot plot |
| `Findings.md` | wording of notes and caveats | Reading notes and warnings |

Only the replication metric `mean_wait_min` is embedded for `D.rep`; the other replication columns are not used by the page.

## Metric definitions and how to read them

**ED waits (NHAMCS).** Time to first physician, APRN or PA contact. This is *not* doctor-only. Counts are **unweighted sample counts**, not national rates. Visits without a reported wait are excluded from wait columns (`n_valid` is the denominator for median and P90). The MIMIC demo source has 222 visits and **no wait time**.

**ED early departure.** Percent of visits carrying any early-departure flag, unweighted.

**OPD and LAB intervals.** Recorded intervals taken from `ELAPSED_MINUTES`. They are **elapsed time between recorded events, not verified queue waiting time**, and are shown in minutes. The KPI notes say the LAB value should be confirmed as elapsed versus waiting time, and that the OPD value should be read according to the metric semantics, before either is presented as a patient wait.

**Mean vs median.** Never mixed. Medians are not averaged across rows. Wherever both appear, they are labeled separately, and the OPD tab shows their gap as a skew indicator. For OPD, the overall median interval is 0.0 minutes while the mean is 100.51, so a single OPD average is misleading; read each stage on its own.

**P90.** The value that 90% of observations are at or below.

**Simulation metrics** (all from `Scenario_Comparison.csv`):

| Field | Meaning | Unit |
|---|---|---|
| `mean_wait_min`, `p90_wait_min` | Mean and 90th-percentile patient wait | minutes |
| `wait_over_30_pct` | Share of patients waiting more than 30 minutes | % (0–100) |
| `mean_visit_min` | Mean visit duration | minutes |
| `avg_queue_open` | Average queue length while the clinic is open | patients |
| `peak_queue` | Peak queue, averaged across replications (not an integer) | patients |
| `utilization_open_pct` | Doctor utilization while open | % (0–100) |
| `overtime_min` | Overtime beyond closing | minutes |
| `wait_reduction_pct`, `wait_saved_min` | Improvement versus Baseline | % and minutes |
| `saved_ci_low`, `saved_ci_high` | 95% confidence interval of wait saved | minutes |

## Key figures shown in the dashboard

These values are read directly from the data embedded in `index.html`.

**ED (NHAMCS, 2019–2022):** 66,573 visits, 56,485 valid waits. Median wait 14 minutes, P90 83 minutes, early departure 3.43%. By year the median is 15 (2019), 11 (2020), 14 (2021) and 14 (2022) minutes. By arrival hour the median ranges from 10 minutes (for example hour 3) to 16 minutes (for example hour 13); the highest P90 is 99 minutes (hour 18).

**OPD (67,909 recorded intervals):**

| Stage | Count | Mean (min) | Median (min) | P90 (min) |
|---|---:|---:|---:|---:|
| lab | 12,156 | 487.96 | 126.0 | 503 |
| imaging | 5,026 | 103.42 | 3.0 | 9 |
| prescription | 50,501 | 7.37 | 0.0 | 7 |
| pharmacy | 226 | 6.96 | 1.0 | 2 |

**LAB explicit wait activities** (50,309 recorded intervals overall):

| Activity | Count | Mean (min) | Median (min) | P90 (min) |
|---|---:|---:|---:|---:|
| Wait for plate validation | 6,081 | 217.52 | 165.11 | 426.9 |
| Wait for finished plate | 166 | 10.77 | 6.23 | 20.4 |
| Wait for sample delete | 213 | 8.36 | 5.16 | 17.1 |
| Wait for sample | 6,303 | 0.24 | 0.14 | 0.3 |

**Simulation (synthetic assumptions):**

| Scenario | Mean wait | P90 wait | Wait > 30 min | Overtime | Utilization | Wait saved (95% CI) |
|---|---:|---:|---:|---:|---:|---|
| Baseline | 80.15 | 147.6 | 77.6% | 18.93 | 96.8% | n/a |
| Add one doctor | 35.95 | 80.9 | 49.6% | 9.54 | 73.9% | 44.2 (42.59–45.81) |
| Redistribute appointments | 19.48 | 39.4 | 24.5% | **40.92** | 92.2% | 60.67 (58.20–63.13) |
| Combined | 3.08 | 9.9 | 0.4% | 15.42 | 72.9% | 77.07 (73.48–80.67) |

Wait and overtime in minutes. Note the trade-off: *Redistribute appointments* cuts waiting sharply but more than doubles overtime compared with Baseline.

## Interaction guide

| Control | Where | Effect |
|---|---|---|
| Tabs | Top navigation | Switch between the five views |
| Group by | ED waits | Year, triage group, arrival hour or source |
| Axis scale | ED, OPD, LAB tabs | Linear or logarithmic axis |
| Statistic | OPD, LAB | OPD: both / mean / median. LAB: mean or median |
| Min count | LAB | Hide activities with fewer records |
| Explicit wait activities only | LAB | Restrict to the four "Wait for ..." activities (on by default) |
| Top | LAB | Show the top 5, 10, 15 or 26 activities |
| Chart metric | Simulation | Mean wait + P90, wait > 30 min, overtime, queue, utilization, mean visit |
| Scenario checkboxes | Simulation | Include or exclude scenarios from charts and the table |
| ◐ | Header | Light / dark theme |
| العربية / English | Header | Language and text direction |

Hover, tap or keyboard-focus a bar to see its tooltip.

## Customizing the dashboard

Everything lives in `index.html`.

- **Data:** the `const D = {...}` object at the start of the script. Replace values (keeping the same field names) to refresh the dashboard. Fields: `ed` (`year`, `triage`, `hour`, `source`), `opd`, `opdp90`, `lab`, `labp90`, `labw`, `kpi`, `sc`, `rep`.
- **Colors:** CSS variables on `:root` (`--a` primary teal, `--b` navy, `--w` amber warning, `--r` alert red, plus `--bg`, `--card`, `--ink`, `--mut`, `--line`). Dark values are defined under `@media (prefers-color-scheme: dark)` and `:root[data-theme=dark]`.
- **Tabs:** the `tabs` array and the `view()` function, where each tab has its own `if(T==n){...}` block.
- **Metrics list for the simulation tab:** the `MET` object (label per field) and the `SU` object (unit per field).
- **Charts:** `hchart()` draws horizontal bar charts, `simChart()` draws the vertical grouped scenario chart.
- **Arabic text:** the `AR` dictionary maps exact English strings to Arabic. Add entries to translate more of the interface.
- **Images:** the header banner and tab banners are base64 images embedded in the file (`IMG` object and the header style). Replace them with your own or with relative file paths to reduce the file size.

## Data-quality notes and known limitations

- **Sources are not linked by patient.** ED (NHAMCS), OPD and LAB come from different systems. Do not read them as one patient journey.
- **ED waits are unweighted.** They describe the sample, not national rates.
- **ED wait definition.** First physician, APRN or PA contact, not doctor-only.
- **MIMIC demo (222 visits)** has no wait time (`n_valid = 0`), so it has no median or P90 in the source grouping. The triage group `not_available` also has 222 visits and no valid wait.
- **Triage groups** `unknown_or_blank` (17,574 visits) and `other_code_check_codebook` (5,078 visits) are data-quality buckets, not triage levels.
- **OPD and LAB values are elapsed intervals**, not verified waiting time. The OPD median is 0.0 minutes because most prescription intervals are 0.
- **LAB system steps.** `timeout`, `Sleep`, `Spawn per sample flow` and similar steps belong to the PCR workflow's technical process, not to patient waiting. They are hidden by default.
- **Label `Receive finishids`** appears exactly as in `lab_activity_summary.csv` and is possibly a typo for "finished IDs". Confirm with the data owner before official use.
- **Simulation data is synthetic.** Results depend on the model's assumptions, were not calibrated to measured hospital data, and should not be presented as real performance. Redistribute appointments carries a large overtime cost that the model reports but does not price.
- **`peak_queue`** is an average of replication peaks, so it is not a whole number.
- **Percent fields** (`wait_over_30_pct`, `utilization_open_pct`) are on a 0–100 scale.
- **Partial Arabic coverage.** Navigation, titles and many labels switch to Arabic, but some text stays in English (for example ED tab text, several Overview cards and parts of the reading note). The translation is a plain string replacement, so the entry for "ED waits" can also alter longer sentences that contain those words. Treat the Arabic mode as a convenience preview.
- **File size.** The file is about 350 KB because three images are embedded as base64.
- **Footer wording.** The footer says the page is a design preview and that a Power BI `.pbix` file would be a separate deliverable built from the same files.

## Deploying on GitHub Pages

1. Make sure the main file is named **`index.html`** (lowercase).
2. Push the repository to GitHub.
3. Open **Settings → Pages**, set the source to your main branch and the `/ (root)` folder, then save.
4. The dashboard will be available at `https://<username>.github.io/<repository>/` after a minute or two.

## ملخص بالعربي

**مرصد الاحتكاك الصحي وسير العمل السريري** هو داشبورد تفاعلي في ملف HTML واحد، من غير مكتبات خارجية، ويشتغل بدون إنترنت. بيعرض خمس صفحات:

- **نظرة عامة:** ست بطاقات KPI وملخص المحاكاة.
- **انتظار الطوارئ (ED waits):** الوسيط والمئين 90 لوقت الانتظار حتى أول تواصل مع طبيب أو APRN أو PA، حسب السنة أو مجموعة الفرز أو ساعة الوصول أو المصدر.
- **مراحل العيادات الخارجية (OPD):** المتوسط مقابل الوسيط لكل مرحلة مع مؤشر الالتواء.
- **أنشطة المعمل (LAB):** أبرز الأنشطة بالمتوسط أو الوسيط، وبشكل افتراضي أنشطة الانتظار الصريحة فقط.
- **سيناريوهات المحاكاة:** مقارنة أربع سيناريوهات (Baseline وAdd one doctor وRedistribute appointments وCombined).

**تنبيهات مهمة:**

- بيانات المحاكاة **افتراضية (synthetic)** وليست قياسات فعلية من مستشفى.
- مصادر الطوارئ والعيادات والمعمل **غير مرتبطة بالمريض**، فمينفعش تتجمع أو تتقارن كرحلة مريض واحدة.
- قيم OPD وLAB هي **فترات مسجلة (ELAPSED_MINUTES)** وليست بالضرورة وقت انتظار، والوسيط مش بيتحسب له متوسط.
- أرقام الطوارئ **غير موزونة** (عينة، مش معدلات قومية).
- سيناريو إعادة توزيع المواعيد بيقلل الانتظار جداً (19.48 دقيقة) لكنه بيرفع الوقت الإضافي لـ 40.92 دقيقة مقابل 18.93 في الأساس.

التفاعل: Tooltip على كل عنصر، مقياس خطي أو لوغاريتمي، فلاتر للعدد وTop N، وضع فاتح وداكن (◐)، وزر للتبديل بين العربية والإنجليزية (الترجمة العربية جزئية).

للنشر على GitHub Pages: سمّي الملف `index.html` وفعّل Pages من إعدادات المستودع.
