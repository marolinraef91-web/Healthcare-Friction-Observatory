# Person 6 — Dashboard Frontend

## 1. Purpose and current implementation status
This folder contains the supplied HTML/CSS shell for the Healthcare Friction & Clinical Workflow Observatory dashboard. The current `index.html` includes document metadata and CSS styling, but its `<body>` is empty. No dashboard components, charts, data loading logic or JavaScript interactions are implemented in the supplied file.

This README therefore documents how to inspect the supplied shell and what is still required; it does not claim that a functional dashboard has been delivered.

## 2. Package contents
- `index.html` — HTML document with embedded CSS variables and responsive layout styles.
- `README.md` — this setup and status guide.
- `SOURCE_CODE_STANDARDS_REVIEW.md` — review of the supplied frontend source and limitations.

## 3. System requirements

### Software
- Modern browser (current Chrome, Edge, Firefox or Safari) to inspect the HTML.
- Text editor or IDE (VS Code recommended) to modify the page.
- Optional local static server (for example, Python's built-in HTTP server) if the frontend later loads local assets or CSV files via browser fetch. A local server is not required to view the current empty HTML shell.

### Hardware
- Any ordinary laptop/desktop capable of running a modern browser.
- No GPU or special hardware required.

## 4. Installation
No package manager or build tool is configured in the supplied frontend. Extract the project ZIP and open this directory in VS Code, or open `index.html` directly in a browser. There is no `package.json`, bundler, framework dependency or backend service in the supplied files.

## 5. Configuration
The current page has CSS theme variables and responsive styling embedded in `index.html`. There is no API endpoint, environment file, data source configuration or authentication setup. No CSV is currently loaded by the HTML page.

When implementing the dashboard, agree the data contract with the analytics contributors before wiring data:
- Person 4 observed analysis exports (for example `KPI_Results.csv`, ED/OPD/Lab summaries and journey/provider summaries).
- Person 5 `Scenario_Comparison.csv` and `replications.csv`, clearly labelled synthetic simulation outputs.

Do not embed private Snowflake credentials or patient-level data in frontend source. Prefer aggregated exports or an authenticated backend if live data access is later introduced.

## 6. Execution guide
To inspect the current page:
1. Extract the ZIP.
2. Open `Person6_Dashboard_Frontend/index.html` in a modern browser.

Alternatively, from this directory run:

```powershell
python -m http.server 8000
```

Then open `http://localhost:8000` in the browser. Stop the server with `Ctrl+C`.

**Expected current behavior:** a blank page, because the supplied HTML body is empty. This confirms that the HTML file opens; it is not evidence of a completed dashboard.

## 7. API documentation
Not applicable to the supplied source. No API client, endpoint, backend integration or JavaScript data-fetching code is present.

## 8. Executable files and deployment
No compiled `.exe`, `.jar` or `.apk` is supplied. The current HTML can be opened locally but is not a functioning dashboard application. No hosted deployment URL, web/mobile deployment, or packaged application is included in this ZIP.

A deployment link can only be provided after a functional dashboard is implemented and published to an approved hosting target (for example, an authorized static web host). Do not present `localhost` as a public deployment URL.

## 9. Completion work required
Before this contributor's work can be described as a deployed dashboard:
1. Implement the dashboard UI in the page body.
2. Add charts, KPI cards, filters and navigation.
3. Connect the approved aggregated Person 4 and Person 5 output files.
4. Validate units, source definitions, refresh process and synthetic-data labels.
5. Test the page in supported browsers and on mobile-sized screens.
6. Publish to an approved hosting service and document the actual deployment URL and access controls.

## 10. Troubleshooting
- Blank page: expected for the current supplied file; no dashboard body has been implemented.
- Local file data-fetch errors: serve the folder with `python -m http.server 8000` rather than opening through `file://` if future JavaScript fetches local files.
- Missing chart/data: no charting library or data integration is included in the current package.
