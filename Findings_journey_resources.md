# Person 4: Patient journey and provider workload (OPD)

Source: `data/opd.csv`, reproduced by `Healthcare_Journey_Resources.ipynb`. These describe recorded intervals; they are not verified queue waits and not hospital-wide rates.

## Patient journey (order of the stages inside one appointment)
- 49,852 of 49,912 appointments have at least one recorded stage interval.
- 81.7% (40,704) have a prescription interval and nothing else; only 17.4% (8,679) have two or more different stage types. Most journeys in this data have a single recorded step.
- Most common paths with two or more stage types: prescription > imaging (2,470); prescription > lab (1,383); imaging > prescription (1,336).
- Gap between the starts of consecutive stages (median / P90, min): prescription > imaging 37 / 121; prescription > lab 18 / 62; imaging > prescription 25 / 71. This is the gap between recorded starts, not a waiting time.
- prescription > prescription happens 525 times. The median gap is 17 min, but the P90 is 1,471 min (about a day): most repeats follow within minutes, and at least one in ten comes a day or more later.
- The order of stages is unknown for 6.0% of appointments (2,994) because two stages start in the same minute, the finest time resolution in the data; they are left out of the path and gap tables.
- A stage that is missing from a path was not necessarily skipped: it may not be recorded (see the recorded-coverage table).

## Provider workload (`RESOURCE_KEY`)
- `RESOURCE_KEY` has the form `opd:provider:<id>`: 98 providers, present on all 50,501 prescription intervals and on no other stage. The data catalog does not define it, and there is no provider name, specialty or department.
- Workload is uneven: the top 10 providers hold 44.1% of the recorded prescription intervals; the median provider has 173 intervals and the busiest 3,700. 32 providers have fewer than 20 intervals and 22 have 1,000 or more.
- Intervals per active day (median / maximum over providers): 3.8 / 21.6.
- Busiest start hours: 07:00 (5,993), 14:00 (5,992), 06:00 (5,916). The time zone of the OPD timestamps is not documented.
- By weekday the busiest is Monday (10,103 intervals) and the quietest Sunday (2,234).

## Limits
- No staff roster, schedule or capacity exists, so utilisation and staffing adequacy cannot be measured; counts per provider are a workload proxy only.
- About two thirds of prescription intervals last 0 minutes (66%), so per-provider timing comparisons are not meaningful.
- Appointments, patients and sources are not linked to ED or Lab data.
