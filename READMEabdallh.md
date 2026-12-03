# Healthcare Friction Observatory — Person 5
## Simulation & What-if Analysis

### Execution status
The simulation was successfully executed with **SimPy 4.1.2** using:

```powershell
python -m pip install -r requirements.txt
python simulation.py --engine simpy
python -m unittest -v
```

The run completed all four scenarios with 100 replications per scenario (400 scenario-replication runs in total). The test suite passed all four tests, including `test_engine_equivalence`, which checks that the SimPy implementation matches the independent reference implementation for a controlled queue example.

**Validation result: 4 tests passed; test suite status `OK`.** The scenario output identifies its engine as `simpy`.

### Model scope and assumptions
This is a discrete-event simulation of a single outpatient doctor queue. It uses 120 synthetic patients per simulated day, an 8-hour (480-minute) opening period, three doctors in the baseline, and consultation durations drawn from a Gamma distribution with shape 4 and scale 3 minutes (mean 12 minutes). In the baseline arrival pattern, approximately 60% of patients arrive during the first two hours. The redistributed-arrival scenario spreads arrivals across the opening period. Patients are served first-come, first-served; doctors are identical; there are no breaks, no-shows, triage priorities, patient abandonment, or other departments. Patients arriving before closing may finish after closing.

The four scenarios are: Baseline (3 doctors, concentrated arrivals), Add one doctor (4 doctors, concentrated arrivals), Redistribute appointments (3 doctors, smoother arrivals), and Combined (4 doctors, smoother arrivals). Each replication uses paired patient arrival and service-time inputs across scenarios to support fair comparisons.

### Important data limitation
The results are **simulation outputs based on synthetic assumptions**, not observed hospital performance and not calibrated to actual patient-level Snowflake data. The successful SimPy run validates execution of the model and its implementation against the reference engine; it does not establish that the assumptions match a real hospital or that the projected improvements will occur in practice.

To calibrate the model, obtain validated arrival timestamps, consultation start/end times, staffing schedules, and relevant operational constraints from the hospital dataset. Estimate arrival and service-time distributions from those records, then compare the simulated baseline against observed historical KPIs before interpreting what-if scenarios for operational decisions. Do not treat waiting-time fields as consultation service duration unless their definitions confirm that meaning.

### Outputs
Running `python simulation.py --engine simpy` writes the following to `results/`:
- `Scenario_Comparison.csv` — mean scenario metrics and paired waiting-time savings.
- `replications.csv` — per-replication metrics for each scenario.
- `mean_wait_min.png` — mean waiting-time comparison.
- `avg_queue_open.png` — average queue during opening hours.
- `utilization_open_pct.png` — doctor utilization during opening hours.
- `overtime_min.png` — overtime after closing.

Use the CSV files for Power BI. Label the page and charts as **Simulated / Synthetic Assumptions** until the model has been calibrated and validated against real operational data.
