# Person 5 — Simulation Findings

## Execution and validation
The model was run successfully with **SimPy 4.1.2**. The command `python simulation.py --engine simpy` completed all four scenarios with 100 replications per scenario. The resulting scenario output records `engine = simpy` and `data_type = synthetic assumptions`.

The command `python -m unittest -v` completed successfully: **4 tests passed, 0 failures, status `OK`**. This includes the engine-equivalence test, which checks that SimPy and the independent reference implementation produce matching results for a controlled test queue.

## Scenario results
The following are the reported averages across 100 replications per scenario:

| Scenario | Doctors | Mean wait (min) | P90 wait (min) | Patients waiting >30 min (%) | Average queue during opening | Doctor utilization during opening (%) | Overtime (min) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 3 | 80.15 | 147.63 | 77.58 | 19.98 | 96.81 | 18.93 |
| Add one doctor | 4 | 35.95 | 80.92 | 49.58 | 8.99 | 73.91 | 9.54 |
| Redistribute appointments | 3 | 19.48 | 39.41 | 24.53 | 4.57 | 92.24 | 40.92 |
| Combined | 4 | 3.08 | 9.92 | 0.36 | 0.76 | 72.87 | 15.42 |

Relative to the simulated baseline, mean waiting time decreased by 55.15% when adding one doctor, 75.69% when redistributing appointments, and 96.16% in the combined scenario. The combined scenario saved an average of 77.07 waiting minutes per patient in this model; the reported approximate paired 95% Monte Carlo confidence interval is 73.48 to 80.67 minutes.

## Interpretation
Within the assumptions of this model, the combined scenario produced the lowest mean waiting time and average queue. Appointment redistribution alone substantially reduced waiting without adding a doctor, but it increased simulated overtime to 40.92 minutes. Adding a doctor alone had the lowest overtime (9.54 minutes) among the tested scenarios. Staffing cost, feasibility, breaks, patient acuity, appointment adherence, and safety constraints were not modeled; therefore, the results do not establish which option is operationally best for a real hospital.

## Limitations and recommended next step
These are **synthetic simulation results**, not actual hospital measurements. The model has not yet been calibrated against Snowflake patient journey data. SimPy execution and the four passing tests establish that the code ran and passed its implemented checks; they do not prove that the model represents a real hospital accurately. The next step is to calibrate arrival patterns and consultation service-time distributions using validated operational timestamps, then validate the simulated baseline against Person 4's actual KPIs before presenting the what-if results as decision support.
