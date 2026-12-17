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
