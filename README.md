# Metro Lab

A metro timetable simulator and optimizer. Build a network or pick a ready-made one, set passenger demand, headways and fleet size, simulate a full day of operation and see where queues build up and where trains run empty. The optimizer tunes headways and the split of trains between lines, and shows the trade-off between passenger comfort and operating cost.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React_19-20232A?logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

<p align="center">
  <img src="docs/screenshots/03-constructor.png" width="49%" alt="Network constructor">
  <img src="docs/screenshots/06-london-comparison.png" width="49%" alt="London simulation and optimization">
</p>

> The user interface is in Russian.

## Features

- **Discrete-event simulation of a full day.** Trains, dwell times, boarding and alighting, limited capacity, blocking on segments and platforms, random delays.
- **Passenger model.** Poisson arrivals, gravity model for destinations, logit route choice with transfers, FIFO boarding.
- **Optimization.** NSGA-II over per-period headways and per-line fleet, a Pareto front and three suggested plans: minimum waiting, fewest empty trains, and a balanced one. The comparison with the original plan can be exported to Excel.
- **Train count calculator.** A formula-based estimate checked against a full simulation.
- **Network editor.** Stations, lines, loops, shared segments, walking transfers, platform screen doors, demand by time interval, CSV import, undo.
- **Visualization.** Canvas animation with seeking, heatmap layers (queues, load, blocking), station and train tables, daily charts.
- **Real data.** A Jubilee + Bakerloo section with station entries from TfL NUMBAT 2025.
- **Formula reference.** A built-in tab that documents every model.

## Quick start

### Docker

Only Docker with Compose v2.20+ is required.

```bash
git clone https://github.com/Dzmitry-Leushukou/Project-Autumn.git
cd Project-Autumn
docker compose up --build -d --wait
```

The app runs at http://localhost:8080, Swagger docs at http://localhost:8080/api/docs.

Use another port with `METRO_PORT=8081 docker compose up --build -d --wait`. Stop with `docker compose down`.

### Local

Requires Python 3.11+ and Node.js 20.19+ (tested on Node 24).

```bash
python scripts/setup.py          # creates .venv, installs Python and npm dependencies
.venv/bin/python scripts/demo.py # starts the API and the frontend, opens the browser
```

On Windows: `.venv\Scripts\python.exe scripts/demo.py`.

Or run the servers separately:

```bash
.venv/bin/python -m uvicorn api.main:app --port 8000   # API: http://127.0.0.1:8000/docs
npm --prefix web run dev                               # UI:  http://127.0.0.1:5173
```

## Usage

1. Pick a scenario above the map and start the simulation.
2. Scrub through the day, switch map layers, check the metrics and tables below the map.
3. Change headways in the schedule block and run again.
4. Start the optimizer, pick one of the suggested plans and run it.
5. Build your own network in the editor tab, save it as JSON or load an existing one.

Bundled networks:

| Scenario | What it shows |
|---|---|
| 01 · Simple line | Baseline: one line, 6 stations |
| 02 · Two lines with a transfer | An interchange station |
| 03 · Line and loop | A loop line |
| 04 · Shared segment | Two lines on the same tracks |
| 05 · 25 stations / 3 lines | A medium-sized network |
| 06 · Four branches | A radial layout |
| 07 · London / TfL NUMBAT 2025 | Real station entries ([sources](datasets/london/sources/ATTRIBUTION.md)) |

## Models

All calculations live in [models/](models/), one model per file. A simulated day flows through them in this order:

**demand → destinations → routes → passenger groups → boarding → train movement and dwell → event simulation → metrics → optimization**

Units: seconds, meters, m/s and m/s².

### Train movement — `movement.py`

A train accelerates at $a$, cruises at $v$ and brakes at $b$. If the segment is long enough to reach full speed ($L \ge v^2/2a + v^2/2b$):

$$
t = \frac{L}{v} + \frac{v}{2a} + \frac{v}{2b}
$$

Otherwise the train never reaches $v$ and peaks at $v_p = \sqrt{2L/(1/a + 1/b)}$, so $t = v_p/a + v_p/b$. An explicit `run_time_s` in the network overrides the formula.

### Dwell time — `station_dwell.py`, `delays.py`

$$
d = d_0 + I_{doors}(t_{open} + t_{close}) + \frac{n_{off} + n_{on}}{q} + \delta
$$

$q$ is the boarding rate of all doors (passengers/s). $I_{doors}$ is 1 at stations with platform screen doors. $\delta$ is a random delay: it happens with probability $p = \min(1, p_0 (n_{on} + n_{off}) / C)$ and its length is log-normal with a given mean and standard deviation.

### Fleet size — `fleet.py`

Cycle time of a line is $T = 2(\sum t_{run} + \sum d_0 + t_{turn})$, and the ideal number of trains for headway $h$ is $N = \lceil T/h \rceil$. A loop has no turnaround and runs in both directions: $T = \sum t_{run} + \sum d_0$, $N = 2\lceil T/h \rceil$. A shared fleet is split between lines by largest remainder, with at least one train per line.

### Demand — `demand.py`, `demand_profile.py`

Station entries are given per time interval. For a simulation step of $s$ seconds the expected number of new passengers is $\lambda = E \cdot s / \Delta$, and the actual number is drawn from $\text{Poisson}(\lambda)$ (or equals $\lambda$ with noise turned off). Synthetic networks use a two-peak daily profile with peaks at 08:30 and 18:00.

### Destinations — `gravity.py`

Without an origin–destination matrix, passengers entering station $i$ pick destination $j$ with a gravity model:

$$
P(j \mid i) = \frac{w_j \, d_{ij}^{-\beta}}{\sum_k w_k \, d_{ik}^{-\beta}}
$$

$w_j$ is the daily entry count of station $j$ (its attractiveness), $d_{ij}$ is the shortest travel time and $\beta$ controls how much distance matters. An explicit OD matrix in the network replaces this model.

### Route choice — `routing.py`, `route_choice.py`, `passenger_classes.py`

Candidate routes are simple paths whose cost is within $(1 + \rho)$ of the cheapest. Each route gets a generalized cost

$$
T_{r,k} = t_{ride} + t_{walk} + \sum w_{leg} + n_{transfer}\,\gamma_k, \qquad w_{leg} = \frac{1}{2\sum_\ell 1/h_\ell}
$$

where $w_{leg}$ is the expected wait for the first suitable train and $\gamma_k$ is the transfer penalty. The choice is a multinomial logit:

$$
P(r \mid k) = \frac{e^{-\theta_k T_{r,k}}}{\sum_m e^{-\theta_k T_{m,k}}}
$$

Passengers are split into $K$ classes with different time sensitivity $\theta_k$ and transfer penalty $\gamma_k$, drawn log-normally around the base values so the mean is preserved. The final route probability is the average over classes.

### Passenger groups and boarding — `passenger_groups.py`, `boarding.py`

Passengers are not simulated one by one. A group $G_{ijr} = N_i \, P(j \mid i) \, P(r \mid i, j)$ holds a fractional number of people with the same origin, destination and route. Trains board matching groups in arrival order (FIFO) until full:

$$
b_i = \min\Big(g_i,\ \max\big(0,\ C_{free} - \sum_{j<i} g_j\big)\Big)
$$

The part that does not fit stays on the platform and counts as a denied boarding.

### Discrete-event simulation — `discrete_events.py`

There is no fixed time step: the simulator always pops the nearest event from a priority queue (passenger arrival, dispatch, arrival, dwell end, departure, transfer, period change). Each directional segment and each platform holds one train at a time, so a delayed train holds back the ones behind it. Each next dispatch is planned from the actual previous one, $t_{k+1} = t_k + h_{p(t_k)}$, where $h_p$ is the headway of the current period. The simulator checks that no passengers are lost:

$$
P_{appeared} = P_{waiting} + P_{riding} + P_{walking} + P_{completed}
$$

### Metrics — `metrics.py`

| Metric | Definition |
|---|---|
| $W$ | Average waiting time per passenger, including transfers and those still waiting at the end |
| $D$ | Denied boardings per passenger (can exceed 1) |
| $LF$, $E$ | Load factor $\sum load / (C \cdot passages)$ and empty share $E = 1 - LF$ |
| $Q_n$ | Peak station queue divided by train capacity |
| $U$ | Trains actually used divided by the fleet |

### Optimization — `objectives.py`, `pareto.py`, `nsga2.py`, `replications.py`

The optimizer searches headways $h_{\ell p}$ for every line and period (within $[h_{min}, h_{max}]$ on a fixed step) and the number of trains $n_\ell$ per line with $\sum n_\ell \le F$. It minimizes two weighted objectives:

$$
f_A = w_W W + w_D D + w_Q Q_n \quad \text{(passengers)}, \qquad f_B = w_E E + w_U U \quad \text{(resources)}
$$

The search is NSGA-II: Pareto ranking, crowding distance, crossover by line, mutation of headways and moving trains between lines, elitist selection. Each candidate is simulated with several seeds, and all candidates use the same seeds so they are compared on the same random demand. From the final front the app suggests the plan with the least waiting, the one with the fewest empty trains, and a balanced one (closest to the origin after normalizing both objectives).

### Train count check — `train_count.py`

Starting from the formula estimate, the app tries fleet sizes from $N - 2$ to $N + 6$ (or headways on the grid) and runs a full simulation for each. The first value where dispatches are on time ($\le 0.1h$ late) and denied boardings stay under the target is the answer.

### Reproducibility — `random_streams.py`

One seed is split with `SeedSequence(seed).spawn(4)` into independent streams for demand, delays, passenger classes and the search, so changing one part of the model does not shift the random numbers of another.

### Limitations

One train type; trains do not switch lines during the day. Platform capacity, escalators, single-track sections and major incidents are not modeled. Routes are chosen on entry and are not changed because of congestion. Default parameters are reasonable assumptions, not a calibration for a specific metro.

## Project layout

```text
models/       math models and the simulator
optimizer/    parallel evaluation of candidates
api/          FastAPI: runs and background optimization jobs
data_io/      network format, validation, TfL import
web/          React + TypeScript, Canvas map, Playwright e2e tests
datasets/     demo networks and TfL source extracts
scripts/      setup, launcher, demo generator, benchmarks
tests/        Python tests
docker/       Dockerfiles and Nginx config
```

The network format is described by the JSON Schema [data_io/network.schema.json](data_io/network.schema.json).

## API

| Request | Purpose |
|---|---|
| `GET /networks`, `GET /networks/{id}` | List and fetch demo networks |
| `POST /validate` | Validate a network without running it |
| `POST /simulate` | Simulate a day, returns `run_id` and metrics |
| `GET /runs/{id}/trajectory`, `GET /runs/{id}/metrics` | Trajectory and detailed metrics of a run |
| `POST /optimize` → `GET /jobs/{id}` | Start an optimization and poll its progress |
| `POST /jobs/{id}/cancel` | Cancel an optimization |
| `POST /train-count` | Find the required number of trains or headway |

Under Docker every path is prefixed with `/api`.

## Tests

```bash
.venv/bin/python -m pytest -q        # models, API, data import
npm --prefix web run build           # type check and build
npm --prefix web run test:e2e        # browser scenarios (Playwright)
```

## References

- K. Deb et al. *A fast and elitist multiobjective genetic algorithm: NSGA-II.* IEEE Trans. Evolutionary Computation, 2002.
- *Headway Optimisation … Timetable Simulation and Simulated Annealing*, 2022. [doi:10.1155/2022/7035214](https://onlinelibrary.wiley.com/doi/10.1155/2022/7035214)
- [TfL Open Data](https://tfl.gov.uk/info-for/open-data-users/our-open-data), [NUMBAT](https://crowding.data.tfl.gov.uk/NUMBAT/Intro_to_NUMBAT.pdf).

## Authors

- Dzmitry Leushukou ([Dzmitry-Leushukou](https://github.com/Dzmitry-Leushukou))
- Ekaterina Gusentsova ([Kasenhova67](https://github.com/Kasenhova67))

## License

The code is released under the [MIT](LICENSE) license. TfL data is subject to the [TfL terms](https://tfl.gov.uk/corporate/terms-and-conditions/transport-data-service), see [ATTRIBUTION.md](datasets/london/sources/ATTRIBUTION.md).
