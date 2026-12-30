# Quant Dev Portfolio

A modular quantitative research and trading platform covering the workflow from idea generation and signal research through backtesting, risk analysis, API delivery, and web tooling. The repository is designed to grow into data pipelines, MLOps and research-agent workflows while keeping a single, tested analytics core.

The project is **local-first**, **cloud-agnostic**, and **free-data-first**. It prioritises reproducible results, clean service boundaries, and honest reporting — including negative research findings and known data limitations.

## Overview

| Capability | Description | Location |
|---|---|---|
| Research library | Signal generation, IC/quintile evaluation, portfolio construction, cost-aware backtesting, risk metrics and point-in-time universe handling | `libs/quant-core/` |
| Research studies | Executed notebooks, generated figures and result tables, with a written research note | `notebooks/`, `docs/research/` |
| Research API | FastAPI endpoints for backtests, momentum, risk metrics and portfolio weights | `platforms/quant-platform/backend/` |
| Web frontend | React + Vite application shell ready for a research dashboard | `platforms/quant-platform/frontend/` |
| Data pipeline | Airflow DAG scaffold and optional local Airflow stack | `services/data-pipeline/`, `docker-compose.airflow.yml` |
| ML / MLOps | MLflow service plus a scikit-learn / MLflow training skeleton | `services/ml-service/`, `docker-compose.yml` |
| Research agents | LangGraph workflow skeleton for research, backtesting, risk checks and simulated execution | `services/agent-service/` |
| Infrastructure & CI | Dockerfiles, local Compose stacks, Terraform placeholder, GitHub Actions | `infra/`, `docker-compose*.yml`, `.github/workflows/ci.yml` |

## Design principles

- **Signal-agnostic research stack.** Signals are represented as date × ticker DataFrames. Evaluation, portfolio construction, backtesting and risk analysis work with any signal matrix, so new signal families plug into the same pipeline.
- **One analytics implementation.** The FastAPI backend calls `quant-core` directly; services do not duplicate metric or backtest formulas.
- **Research first, then promotion.** Hypotheses are explored in `notebooks/` and validated logic is moved into `libs/quant-core/` with unit tests.
- **Costs, timing and point-in-time data by default.** The backtester applies one-period execution lag, turnover-based costs and gross-leverage normalisation; membership is reconstructed from historical index changes.
- **Honest reporting.** Known gaps — such as incomplete free price history for delisted companies — are measured and reported rather than hidden.
- **Explicit placeholders.** Unfinished services identify themselves as scaffolds and do not fabricate results.

## Architecture at a glance

```
Data sources (PIT membership, market prices)
        |
        v
Research notebooks (notebooks/) ──► research note & outputs (docs/research/, figures/, results/)
        |
        v  promote validated logic
quant-core library (libs/quant-core)
  signals · evaluation · portfolio · backtest · risk · universe
        |
        +──────────────────────────────┐
        v                              v
FastAPI backend                  Services & platform components
(platforms/quant-platform/backend)   ├── Airflow pipelines (services/data-pipeline)
        |                              ├── ML + MLflow (services/ml-service)
        v                              ├── LangGraph agents (services/agent-service)
React frontend                         └── TimescaleDB / Redis / MLflow (docker-compose)
(platforms/quant-platform/frontend)
```

Research logic flows in one direction: ideas are explored in notebooks, promoted into the library with tests, and exposed through the API and frontend.

## Repository layout

```
quant-dev/
├── libs/quant-core/                       # pip-installable analytics library + tests
│   ├── quant_core/
│   │   ├── signals.py                     # momentum signal generators, price helpers
│   │   ├── evaluation.py                  # forward returns, IC, quintiles
│   │   ├── portfolio.py                   # equal-weight, rank and quantile weights
│   │   ├── backtest.py                    # cost-aware, leverage-normalised backtester
│   │   ├── risk.py                        # Sharpe, Sortino, VaR/CVaR, drawdown, alpha/beta
│   │   └── universe.py                    # point-in-time membership panel
│   ├── tests/                             # unit tests for all library modules
│   └── pyproject.toml
├── notebooks/
│   ├── 01_momentum_research.ipynb         # executed cross-sectional momentum study
│   ├── momentum_data.py                   # PIT membership + Yahoo price cache helpers
│   ├── data/                              # local data cache (gitignored)
│   ├── figures/                           # generated PNG figures
│   └── results/                           # generated CSV tables
├── platforms/quant-platform/
│   ├── backend/
│   │   ├── app/main.py                    # FastAPI entrypoint
│   │   ├── app/api/v1/endpoints/          # health, backtest, risk, portfolio routes
│   │   ├── app/schemas/                   # Pydantic request/response models
│   │   ├── app/services/                  # quant-core wiring + yfinance market data
│   │   ├── tests/                         # API tests
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── frontend/                          # React + Vite shell, Dockerfile, lockfile
├── services/
│   ├── data-pipeline/                     # Airflow DAG scaffold + requirements
│   ├── ml-service/                        # Ridge/MLflow training skeleton + requirements
│   └── agent-service/                     # LangGraph research-agent skeleton + requirements
├── infra/
│   ├── docker/                            # Airflow + MLflow Dockerfiles
│   └── terraform/                         # cloud-agnostic IaC placeholder
├── docs/
│   ├── architecture.md                    # components, service boundaries, data flow
│   ├── deployment-railway.md              # Railway / VPS deployment notes
│   └── research/momentum-sp500.md         # cross-sectional momentum research note
├── .github/workflows/ci.yml               # quant-core, backend tests, frontend build
├── .env.example                           # backend environment template
├── docker-compose.yml                     # local core stack
├── docker-compose.airflow.yml             # optional local Airflow stack
└── README.md
```

## Components

### `libs/quant-core` — shared analytics library

A pip-installable Python library (version `0.2.0`) with no service dependencies. It is the single source of truth for quantitative logic:

- **Signals:** momentum signal generators (plain, volatility-adjusted and residual) plus simple price-to-monthly conversion helpers. New signal families can be supplied as date × ticker DataFrames.
- **Evaluation:** forward returns, Spearman information coefficient, IC summary statistics, quintile returns and Q5−Q1 spreads.
- **Portfolio construction:** equal weight, top-N rank weights, quantile long-only and long-short weights with configurable gross leverage.
- **Backtesting:** target weights decided at date $t$ earn the next period's return (`shift(1)` internally), rows are normalised to gross leverage, and transaction costs equal turnover × bps.
- **Risk / performance:** CAGR, annualized volatility, Sharpe, Sortino, historical VaR/CVaR, max drawdown, t-statistic, and CAPM alpha/beta.
- **Universe:** point-in-time membership panel built from historical index-change data.

Optional dependency groups: `[dev]` (pytest, ruff, notebook execution, matplotlib), `[data]` (yfinance, pyarrow, requests) and `[optimization]` (cvxpy, reserved for portfolio optimisers).

### `notebooks/` and `docs/research/` — research

Research studies live in `notebooks/`, with generated outputs committed under `notebooks/figures/` and `notebooks/results/`. The research stack is signal-agnostic: a new signal is evaluated through the same IC/quintile analysis, portfolio construction, cost-aware backtesting, risk metrics and out-of-sample protocol.

**Cross-sectional momentum in the S&P 500 (2010–2024)** — `notebooks/01_momentum_research.ipynb`

- Uses point-in-time S&P 500 membership, cached Yahoo adjusted closes, a 2010–2021 design sample and a 2022–2024 holdout, with 10 bps one-way costs as the baseline.
- Finds no reliable standalone momentum edge in this sample: design long-only 12-1 momentum earned 14.39% CAGR (Sharpe 1.01, max drawdown −22.50%) versus SPY 15.33% / 1.12 / −19.45% and equal-weight universe 15.93% / 1.05 / −26.96%. The long-short version lost money (CAGR −1.89%, Sharpe −0.17). Holdout results were positive but statistically insignificant.
- Tests costs, sub-periods, signal variants, a parameter grid, the 2020 momentum crash and multiple-testing adjustments, logging all configurations.
- **Important data caveat:** membership is point-in-time, but Yahoo price history covers only 78.0% of 2010–2024 S&P 500 member-months (61% minimum in 2010; ~95% by 2024; 276 of 872 historic tickers missing). The study is therefore not survivorship-free.

Read the full analysis and limitations in [`docs/research/momentum-sp500.md`](docs/research/momentum-sp500.md).

### `platforms/quant-platform/` — research platform

**Backend (`backend/`):** FastAPI service wired directly to `quant-core`, with Pydantic schemas, a service layer, environment-based CORS configuration and API tests.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/` | Service metadata |
| `POST` | `/api/v1/backtest/run` | Backtest explicit price and target-weight matrices |
| `POST` | `/api/v1/backtest/momentum` | Backtest cross-sectional momentum on tickers via yfinance |
| `POST` | `/api/v1/risk/metrics` | Historical VaR/CVaR, volatility, Sharpe, Sortino, max drawdown, t-statistic |
| `POST` | `/api/v1/portfolio/weights` | Rank a signal into long-only or long-short weights |

Interactive OpenAPI documentation is served at `/docs` while the API is running.

**Frontend (`frontend/`):** React + Vite application shell with a backend health check and configurable `VITE_API_URL`. It is a working build target and starting point for the planned research dashboard (running backtests, viewing metrics and charts).

### `services/` — pipelines, ML and agents

- **`data-pipeline/`** — Airflow DAG scaffold (`daily_market_data_ingestion`) with placeholder `fetch_prices`, `compute_signals`, `store_to_timescaledb` and `alert_on_completion` tasks. The Airflow runtime is defined in `docker-compose.airflow.yml`; tasks are not yet wired to a real data source or database.
- **`ml-service/`** — skeleton `train_return_forecast` function using a Ridge regression with MLflow logging and model registration. Not yet connected to the research data, pipeline, or API.
- **`agent-service/`** — LangGraph skeleton with `researcher → backtest → risk → trader` nodes. The backtest node returns `not_implemented` and the risk node blocks execution unless real metrics are present; no performance numbers are fabricated.

### `infra/` and deployment

- `docker-compose.yml` defines the local core stack: TimescaleDB, Redis, MLflow, FastAPI backend and React frontend.
- `docker-compose.airflow.yml` is a separate optional Airflow stack (Postgres metadata database, init job, LocalExecutor webserver and scheduler).
- `infra/docker/` contains Airflow and MLflow Dockerfiles; `infra/terraform/` is a minimal Terraform placeholder.
- **Preferred deployment target:** Railway, with separate backend and frontend services and managed PostgreSQL/Redis. Alternatives include FastAPI Cloud, a VPS running Docker Compose, and AWS later. See [`docs/deployment-railway.md`](docs/deployment-railway.md).
- The Compose stacks require Docker and have not been runtime-tested in the development environment.

## Getting started

Requires Python 3.11+ and Node 20.19+ (or 22+).

```bash
# 1. Python environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e "libs/quant-core[dev,data]"
pip install -r platforms/quant-platform/backend/requirements.txt

# 2. Reproduce the momentum research study
#    (downloads and caches free data under notebooks/data/)
python notebooks/momentum_data.py
jupyter nbconvert --to notebook --execute notebooks/01_momentum_research.ipynb --inplace

# 3. Run the API
cd platforms/quant-platform/backend
uvicorn app.main:app --reload      # http://localhost:8000/docs

# 4. Run the frontend shell (new terminal)
cd platforms/quant-platform/frontend
npm ci
npm run dev                        # http://localhost:3000
```

Copy `.env.example` to `platforms/quant-platform/backend/.env` if you want to override local defaults. The backend reads `DATABASE_URL`, `REDIS_URL`, `MLFLOW_TRACKING_URI` and `CORS_ORIGINS`; the frontend reads `VITE_API_URL` (default `http://localhost:8000`).

### Docker Compose

```bash
# Core local stack: TimescaleDB, Redis, MLflow, backend, frontend
docker compose up -d

# Optional Airflow stack (separate)
docker compose -f docker-compose.airflow.yml up -d
```

### Testing and CI

```bash
# Library and API tests
pytest libs/quant-core/tests platforms/quant-platform/backend/tests -q

# Lint
ruff check libs/quant-core/quant_core libs/quant-core/tests \
  platforms/quant-platform/backend/app platforms/quant-platform/backend/tests

# Frontend production build
cd platforms/quant-platform/frontend
npm ci
npm run build
```

The GitHub Actions workflow in `.github/workflows/ci.yml` runs the quant-core tests, backend tests and frontend build on pushes and pull requests to `main`. The unit tests cover signals, evaluation, portfolio construction, backtesting, risk metrics and the universe panel; the API tests cover the endpoints and error paths.

## Tech stack

| Layer | Tooling |
|---|---|
| Research / quant core | Python, pandas, NumPy, SciPy, matplotlib, Jupyter / nbclient |
| Backend API | FastAPI, Pydantic, Pydantic Settings, uvicorn |
| Frontend | React, Vite |
| Data / orchestration | Apache Airflow, PostgreSQL / TimescaleDB, Redis |
| MLOps | MLflow, scikit-learn, PyTorch / Prophet (planned) |
| Agents | LangGraph / LangChain |
| CI / DevOps | GitHub Actions, Docker, Docker Compose, Terraform |
| Deployment | Railway (preferred), FastAPI Cloud, self-hosted VPS, AWS later |

## Roadmap

- **Research:** add value, quality, reversal, low-volatility, composite and ML-based signals; introduce factor risk models; improve data coverage toward delisting-complete sources.
- **Portfolio construction:** add mean-variance optimisation, risk parity, Black-Litterman and hierarchical risk parity using SciPy / cvxpy, with Gurobi / CPLEX compatibility where available.
- **Platform:** build the full React research dashboard and add database persistence for research runs and portfolios.
- **Data pipeline:** connect Airflow ingestion, signal refresh and TimescaleDB writes to real data sources.
- **ML / MLOps:** build return-forecasting and anomaly-detection models with MLflow experiment tracking and model registry.
- **Agents:** connect the LangGraph research/risk/execution workflow to `quant-core` and real data.

## Development workflow

- Develop each feature or phase on a dedicated branch, run tests/lint/build, review the diff, then merge to `main`.
- Keep new analytics in `libs/quant-core` with tests; expose them through services rather than duplicating logic.
- Keep studies reproducible and document negative results, data gaps and modelling assumptions.

## Documentation

- [`docs/architecture.md`](docs/architecture.md) — components, service boundaries and data flow
- [`docs/deployment-railway.md`](docs/deployment-railway.md) — Railway and alternative deployment notes
- [`docs/research/momentum-sp500.md`](docs/research/momentum-sp500.md) — cross-sectional momentum research note

## License

MIT — see [LICENSE](LICENSE).
