# Person 5 — Simulation & What-if Analysis

## 1. Purpose
This component implements a discrete-event simulation of a single outpatient doctor queue. It compares a baseline with staffing and appointment-scheduling what-if scenarios using SimPy, Pandas, NumPy and Matplotlib.

## 2. Package contents
- `simulation.py` — SimPy simulation, independent reference scheduler, scenario runner and metrics.
- `Simulation.ipynb` — notebook entry point.
- `test_simulation.py` — automated unit and engine-equivalence tests.
- `requirements.txt` — dependencies.
- `Findings.md` — scenario findings, assumptions and limitations.
- `results/` — generated CSV summaries and charts after execution.

## 3. System requirements

### Software
- Python 3.10+ recommended (the supplied run was completed on Python 3.13).
- Packages in `requirements.txt`: SimPy 4.1.x, pandas, numpy and matplotlib.
- Terminal/PowerShell; Jupyter is optional for the notebook.
- No database connection or Snowflake credentials are required for this synthetic simulation.

### Hardware
- Ordinary laptop/desktop; 4 GB RAM recommended.
- A small amount of free disk space for CSV and PNG outputs.
- No GPU or special hardware is required.

## 4. Installation
Open a terminal in the directory containing `simulation.py`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

To verify SimPy:

```powershell
python -c "import simpy; print(simpy.__version__)"
```

The tested environment reported SimPy 4.1.2. If PowerShell blocks environment activation, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for the current terminal only. An existing Python environment can be used with `python -m pip install -r requirements.txt`.

## 5. Configuration
The default model parameters are defined near the top of `simulation.py`:
- `N = 120` patients per simulated day.
- `HORIZON = 480` minutes.
- `REPS = 100` replications.
- `SEED = 2026` for reproducibility.
- Four scenarios are defined in `SCENARIOS`: baseline, add one doctor, redistribute appointments, and combined.

The service-time distribution, arrival patterns, doctor counts and replication count can be changed in the source code. Document any parameter changes and rerun the tests. Results are written to `results/` by default. The command-line options `--engine`, `--reps` and `--output` are supported.

## 6. Execution guide

Run the SimPy experiment:

```powershell
python simulation.py --engine simpy
```

Run the tests:

```powershell
python -m unittest -v
```

The verified run used SimPy 4.1.2, completed 100 replications for each of four scenarios (400 scenario-replication runs), and passed all four tests including `test_engine_equivalence`. The equivalence test compares SimPy with the independent reference implementation for a controlled queue example.

To run with a different replication count or output directory:

```powershell
python simulation.py --engine simpy --reps 200 --output results_200
```

To use the independent reference engine (for comparison/testing only):

```powershell
python simulation.py --engine reference
```

To use the notebook, start Jupyter in this directory, open `Simulation.ipynb`, and run all cells.

### Generated outputs
- `results/Scenario_Comparison.csv` — average metrics and paired waiting-time savings by scenario.
- `results/replications.csv` — per-replication scenario metrics.
- `results/mean_wait_min.png` — waiting-time comparison.
- `results/avg_queue_open.png` — average queue during opening hours.
- `results/utilization_open_pct.png` — doctor utilization during opening hours.
- `results/overtime_min.png` — overtime after closing.

## 7. Model assumptions and limitations
This is a single outpatient consultation queue with 120 synthetic patients per 480-minute day, three doctors in the baseline, and consultation durations drawn from Gamma(shape 4, scale 3), mean 12 minutes. Approximately 60% of baseline arrivals occur during the first 120 minutes; the redistributed scenario spreads arrivals across the opening period. Service is first-come, first-served. Doctors are identical. Breaks, triage priorities, no-shows, abandonment, costs, and other departments are not modelled. Patients may finish after closing.

Outputs are **synthetic simulation results**, not observed hospital performance and not calibrated to patient-level Snowflake data. Passing the engine-equivalence test verifies implementation consistency for the test case; it does not validate the model assumptions against a real hospital. Calibrate with verified arrival timestamps, consultation start/end times, staffing rosters and operational constraints before using the results for operational decisions.

## 8. API documentation
No REST/GraphQL API is exposed. The supported interface is the Python command line and notebook. Command-line options are:
- `--engine {simpy,reference}`
- `--reps INTEGER`
- `--output DIRECTORY`

## 9. Executable files and deployment
No compiled `.exe`, `.jar` or `.apk` is included. This is a local Python simulation, not a hosted web/mobile application. No public deployment URL is supplied. Run the Python script or notebook locally as described above.

## 10. Dashboard handoff
Import `results/Scenario_Comparison.csv` into Power BI for scenario-level KPIs and comparison charts. Use `replications.csv` for distributions, replication-level variability and uncertainty analysis. Label all such visuals **Simulated / Synthetic Assumptions** and keep them separate from Person 4 observed descriptive metrics.
