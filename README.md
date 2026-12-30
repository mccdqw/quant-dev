# Quant Dev Portfolio

A quantitative development monorepo for systematic investing: research notebooks, a tested analytics library, a FastAPI research service, a React frontend, Airflow pipeline scaffolding, MLflow-ready MLOps, and a LangGraph agent skeleton.

The project is built incrementally and is **local-first**, **cloud-agnostic**, and **free-data-first**. It prioritises reproducible results, clean service boundaries, and honest reporting — including negative research findings and known data limitations.

## Architecture at a glance

```
Research (notebooks/)
        |
        v
quant-core library (libs/quant-core)  <-- unit-tested signals, evaluation, portfolio, backtest, risk
        |
        v
FastAPI backend (platforms/quant-platform/backend)  <-- REST API
        |
        v
React + Vite frontend (platforms/quant-platform/frontend)  <-- research portal shell

Supporting services (scaffolded / in progress):
  Airflow DAGs (services/data-pipeline) --> TimescaleDB / Redis
  ML service + MLflow (services/ml-service, docker-compose)
  LangGraph research agent (services/agent-service)
  Docker / Compose / Terraform (infra/, docker-compose*.yml)
```

Research logic flows in one direction: ideas are explored in `notebooks/`, promoted into `libs/quant-core/` with tests, and exposed through the FastAPI backend. Services do not duplicate analytics formulas.

## Implementation snapshot

- **Implemented and tested:** `libs/quant-core` (31 unit tests), the point-in-time momentum research study and its outputs, the FastAPI research API (6 API tests), and CI for quant-core/backend tests plus the frontend production build.
- **Minimal shell:** the React frontend currently provides a backend health check; the research dashboard is planned.
- **Scaffolded / placeholder:** Airflow DAG and compose stack, ML/MLflow training skeleton, LangGraph agent skeleton, Terraform placeholder, and the local Docker Compose stack. The compose stacks were authored but not runtime-tested here because Docker is unavailable in the development environment.

## Research framework

The research layer is designed as a general, **signal-agnostic framework**:

- **Signal-agnostic infrastructure:** evaluation (IC, quintiles), portfolio construction (equal weight, rank and quantile weights), the cost-aware backtester, risk/performance metrics, the point-in-time universe panel, and the research protocol (design/holdout split, cost sensitivity, trial log, deflated Sharpe, limitations) operate on any date × ticker signal matrix and target-weight matrix.
- **Signals:** `signals.py` currently implements momentum variants (`momentum_signal`, `residual_momentum_signal`). Adding value, quality, reversal, low-volatility, composite or ML-based signals means adding a new signal generator that returns a date × ticker DataFrame (plus handling its data/coverage requirements), then reusing the existing evaluation, portfolio, backtest and risk layers.
- **API generality:** `/api/v1/backtest/run`, `/api/v1/risk/metrics` and `/api/v1/portfolio/weights` are generic; `/api/v1/backtest/momentum` is a momentum-specific convenience endpoint.
- **Momentum is the first reference implementation**, not the limit of the framework.

### First reference study: momentum

The first completed study asks whether classic 12-1 cross-sectional momentum survived among S&P 500 stocks once we use point-in-time index membership, realistic costs, and a holdout period:

- **Sample:** 2010–2024, design 2010–2021, holdout 2022–2024; 10 bps one-way costs baseline.
- **Result:** no reliable standalone edge. Design long-only 12-1 momentum earned 14.39% CAGR (Sharpe 1.01, max drawdown −22.50%) versus SPY 15.33% / 1.12 / −19.45% and equal-weight universe 15.93% / 1.05 / −26.96%. The long-short version lost money (CAGR −1.89%, Sharpe −0.17). The holdout was mildly positive but statistically insignificant (long-only Sharpe 0.48 vs SPY 0.58; IC +0.024, t = 0.69).
- **Robustness:** 6-1, 9-1, risk-adjusted and residual variants did not beat SPY's design Sharpe; all 15 configurations are logged. The best of 12 grid cells (9-1 lookback, 3-month hold) had a 1.15 in-sample Sharpe but fell to 0.49 on the holdout.
- **Important data caveat:** membership is point-in-time, but Yahoo price history covers only **78.0% of 2010–2024 S&P 500 member-months** (61% minimum in 2010; ~95% by 2024; 276 of 872 historic tickers missing). This is not a survivorship-free backtest.

These empirical results apply **specifically to 12-1 momentum in the S&P 500 over 2010–2024**; they do not establish anything about other signals or markets. Full analysis, limitations and figures: [`docs/research/momentum-sp500.md`](docs/research/momentum-sp500.md) · executed notebook [`notebooks/01_momentum_research.ipynb`](notebooks/01_momentum_research.ipynb) · outputs under [`notebooks/results/`](notebooks/results/) and [`notebooks/figures/`](notebooks/figures/).

## Repository layout

```
quant-dev/
├── libs/quant-core/                       # pip-installable analytics library + tests
│   ├── quant_core/
│   │   ├── signals.py                     # momentum, risk-adjusted, residual momentum
│   │   ├── evaluation.py                  # forward returns, IC, quintiles
│   │   ├── portfolio.py                   # equal-weight, rank and quantile weights
│   │   ├── backtest.py                    # cost-aware, leverage-normalised backtester
│   │   ├── risk.py                        # Sharpe, Sortino, VaR/CVaR, drawdown, alpha/beta
│   │   └── universe.py                    # point-in-time membership panel
│   └── tests/                             # 31 unit tests
├── notebooks/
│   ├── 01_momentum_research.ipynb         # executed momentum study
│   ├── momentum_data.py                   # PIT membership + Yahoo price cache helpers
│   ├── data/                              # local data cache (gitignored)
│   ├── figures/                           # generated PNG figures
│   └── results/                           # generated CSV tables
├── platforms/quant-platform/
│   ├── backend/                           # FastAPI app, schemas, services, tests
│   │   ├── app/main.py
│   │   ├── app/api/v1/endpoints/          # health, backtest, risk, portfolio
│   │   ├── app/schemas/                   # Pydantic request/response models
│   │   └── app/services/                  # quant-core wiring + yfinance market data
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
│   └── research/momentum-sp500.md         # momentum research note
├── .github/workflows/ci.yml               # CI: quant-core, backend tests, frontend build
├── .env.example                           # backend environment template
├── docker-compose.yml                     # local core stack
├── docker-compose.airflow.yml             # optional local Airflow stack
└── README.md
```

## Components

### `libs/quant-core` — shared analytics library

A pip-installable Python library (`0.2.0`) with no service dependencies. It is the single source of truth for quantitative logic:

- **Signals (first implementation: momentum):** 12-1 and general lookback/skip momentum, volatility-adjusted momentum, residual momentum against a benchmark. New signal families can be added here as date × ticker DataFrames.
- **Evaluation (generic):** forward returns, Spearman information coefficient, IC summary statistics, quintile returns and Q5−Q1 spreads — works with any signal matrix.
- **Portfolio construction (generic):** equal weight, top-N rank weights, quantile long-only and long-short weights with configurable gross leverage.
- **Backtesting (generic):** target weights decided at date $t$ earn the next period's return (`shift(1)` internally), rows normalised to gross leverage, transaction costs = turnover × bps.
- **Risk / performance (generic):** CAGR, annualized volatility, Sharpe, Sortino, historical VaR/CVaR, max drawdown, t-statistic, CAPM alpha/beta.
- **Universe:** point-in-time membership panel from historical index-change data (generic given membership history; S&P 500 is the first dataset).

Install extras: `[dev]` (pytest, ruff, notebook execution, matplotlib), `[data]` (yfinance, pyarrow, requests), `[optimization]` (cvxpy, for future portfolio optimisers).

### `notebooks/` — research

- `01_momentum_research.ipynb`: the executed momentum reference study, producing the CSVs in `notebooks/results/` and figures in `notebooks/figures/`.
- `momentum_data.py`: downloads and caches the point-in-time S&P 500 membership history and Yahoo adjusted closes under `notebooks/data/` (gitignored).
- `notebooks/` is where new hypotheses are explored before any production promotion.

### `platforms/quant-platform/` — research platform

**Backend (`backend/`):** FastAPI service wired directly to `quant-core`, with Pydantic schemas, service layer, CORS configuration via environment variables, and pytest coverage.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/` | Service metadata |
| `POST` | `/api/v1/backtest/run` | Backtest explicit price and target-weight matrices |
| `POST` | `/api/v1/backtest/momentum` | Backtest cross-sectional momentum on tickers via yfinance |
| `POST` | `/api/v1/risk/metrics` | Historical VaR/CVaR, volatility, Sharpe, Sortino, max drawdown, t-statistic |
| `POST` | `/api/v1/portfolio/weights` | Rank a signal into long-only or long-short weights |

Interactive OpenAPI docs are served at `/docs` when the API is running.

**Frontend (`frontend/`):** React + Vite shell with a backend health check. It exists as a working build target and starting point; the full research dashboard (running backtests, viewing metrics and charts) is planned.

### `services/` — pipelines, ML and agents

- **`data-pipeline/`** — Airflow DAG scaffold (`daily_market_data_ingestion`) with placeholder `fetch_prices`, `compute_signals`, `store_to_timescaledb` and `alert_on_completion` tasks. The Airflow runtime can be started with `docker-compose.airflow.yml`; tasks are not yet wired to a real data source or database.
- **`ml-service/`** — skeleton `train_return_forecast` function using a Ridge regression and MLflow logging/model registration. Not yet connected to the research data, pipeline, or API.
- **`agent-service/`** — LangGraph skeleton with `researcher → backtest → risk → trader` nodes. The backtest node explicitly returns `not_implemented` and the risk node blocks execution unless real metrics are present; nothing here fabricates performance numbers.

### `infra/` and deployment

- `docker-compose.yml` defines the local core stack: TimescaleDB, Redis, MLflow, FastAPI backend and React frontend.
- `docker-compose.airflow.yml` is a separate optional Airflow stack (Postgres metadata DB, init job, LocalExecutor webserver and scheduler).
- `infra/docker/` contains Airflow and MLflow Dockerfiles; `infra/terraform/` is a minimal Terraform placeholder.
- **Preferred deploy target:** Railway, with separate backend and frontend services and managed PostgreSQL/Redis. Alternatives: FastAPI Cloud, a VPS running Docker Compose, or AWS later. See [`docs/deployment-railway.md`](docs/deployment-railway.md).
- Note: the compose stacks were authored but not started in this environment (Docker unavailable); they have not been verified end-to-end.

## Quickstart (local)

Requires Python 3.11+ and Node 20.19+ (or 22+).

```bash
# 1. Python environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e "libs/quant-core[dev,data]"
pip install -r platforms/quant-platform/backend/requirements.txt

# 2. Run tests and lint
pytest libs/quant-core/tests platforms/quant-platform/backend/tests -q
ruff check libs/quant-core/quant_core libs/quant-core/tests \
  platforms/quant-platform/backend/app platforms/quant-platform/backend/tests

# 3. Reproduce the momentum research study (downloads/caches free data under notebooks/data/)
python notebooks/momentum_data.py
jupyter nbconvert --to notebook --execute notebooks/01_momentum_research.ipynb --inplace

# 4. Run the API
cd platforms/quant-platform/backend
cp ../../../.env.example .env      # optional local overrides; adjust as needed
uvicorn app.main:app --reload      # http://localhost:8000/docs

# 5. Run the frontend shell (new terminal)
cd platforms/quant-platform/frontend
npm ci
npm run dev                        # http://localhost:3000
```

The backend reads environment variables such as `DATABASE_URL`, `REDIS_URL`, `MLFLOW_TRACKING_URI` and `CORS_ORIGINS` (defaults allow `http://localhost:3000` and `http://localhost:8000`); see `.env.example`.

### Docker Compose

```bash
# Core local stack: TimescaleDB, Redis, MLflow, backend, frontend
docker compose up -d

# Optional Airflow stack (separate)
docker compose -f docker-compose.airflow.yml up -d
```

Docker is required and these stacks have not been runtime-tested in the current environment.

## Tech stack

| Layer | Tooling |
|---|---|
| Research / quant core | Python, pandas, NumPy, SciPy, matplotlib, nbclient / Jupyter |
| Backend API | FastAPI, Pydantic, Pydantic Settings, uvicorn |
| Frontend | React, Vite (minimal shell today; dashboard planned) |
| Data / orchestration | Apache Airflow (scaffolded), PostgreSQL / TimescaleDB, Redis (compose) |
| MLOps | MLflow, scikit-learn, PyTorch / Prophet (planned) |
| Agents | LangGraph / LangChain (skeleton) |
| CI / DevOps | GitHub Actions, Docker, docker-compose, Terraform placeholder |
| Deployment target | Railway (preferred); FastAPI Cloud, VPS, AWS later |

## Roadmap

- **Research:** expand beyond momentum to value, quality, reversal, low-volatility, composite and ML-based signals; add factor risk models and portfolio optimisers (mean-variance, risk parity, Black-Litterman, hierarchical risk parity — using SciPy / cvxpy, with Gurobi / CPLEX compatibility where available); improve data coverage toward delisting-complete sources.
- **Platform:** build the full React research dashboard (run backtests, inspect metrics and charts) and add database persistence.
- **Data pipeline:** wire Airflow ingestion, signal refresh and TimescaleDB writes to real data sources.
- **ML / MLOps:** build forecasting and anomaly models, with MLflow tracking and model registry.
- **Agents:** connect the LangGraph research/risk/execution workflow to `quant-core` and real data.

## Development workflow

- Work on a branch per phase or feature, run tests/lint/build, review the diff, then merge to `main`.
- Keep research results reproducible and report negative outcomes and data gaps honestly.
- Keep analytics in `libs/quant-core`; services consume it rather than re-implementing formulas.

## Documentation

- [`docs/architecture.md`](docs/architecture.md) — components, service boundaries and data flow
- [`docs/deployment-railway.md`](docs/deployment-railway.md) — Railway and alternative deployment notes
- [`docs/research/momentum-sp500.md`](docs/research/momentum-sp500.md) — momentum research note

## License

MIT — see [LICENSE](LICENSE).
