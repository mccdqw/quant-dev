# Architecture Overview

The repository is organised so that research code graduates into a tested library first, and services consume that library rather than re-implementing analytics. The current build is local-first; cloud deployment targets are documented separately (`deployment-railway.md`).

## Current Components

```
notebooks/                       research and executed studies
  momentum_data.py               PIT S&P 500 membership + yfinance cache
  01_momentum_research.ipynb     Phase 1 momentum study (executed)
          |
          v
libs/quant-core/                 pip-installable, unit-tested library
  signals.py                     momentum, risk-adjusted, residual momentum
  evaluation.py                  IC, quintile returns, summaries
  portfolio.py                   quantile / rank weights, equal weight
  backtest.py                    cost-aware, gross-leverage-normalised backtester
  risk.py                        Sharpe, Sortino, VaR/CVaR, drawdown, CAPM metrics
  universe.py                    point-in-time membership panel
          |
          v
platforms/quant-platform/
  backend/                       FastAPI service
    /health                      liveness
    /api/v1/backtest/run         explicit price/weight matrices
    /api/v1/backtest/momentum    yfinance momentum backtest
    /api/v1/risk/metrics         risk metrics for a return series
    /api/v1/portfolio/weights    rank signal into long/short weights
  frontend/                      React + Vite shell (health check today; full dashboard next)

services/
  data-pipeline/                 Airflow DAG scaffold (placeholder tasks)
  ml-service/                    ML service placeholder
  agent-service/                 LangGraph stub; no fabricated metrics

infra/                           Airflow Dockerfile, MLflow Dockerfile placeholder, Terraform placeholder
```

## Local Stack (docker-compose)

The root `docker-compose.yml` defines:

- **db** — TimescaleDB (`timescale/timescaledb:latest-pg16`) for time-series storage once services are wired to it.
- **redis** — cache / broker.
- **mlflow** — experiment tracking and model registry (pinned `ghcr.io/mlflow/mlflow:v2.16.2`).
- **backend** — FastAPI on port 8000, built from the repo root so `libs/quant-core` is installed editable in the image. Depends on healthy `db` and `redis`.
- **frontend** — React/Vite dev server on port 3000, calling the backend via `VITE_API_URL`.

An optional `docker-compose.airflow.yml` adds a self-contained Airflow stack (Postgres metadata DB, init job, LocalExecutor webserver and scheduler) using `infra/docker/Dockerfile.airflow` and mounting `services/data-pipeline/dags/`. It is separate from the core compose file so Airflow is only started when needed.

> Runtime status: the compose files were written but not started in the development environment because Docker was unavailable. They are configuration, not yet verified end-to-end. The backend, quant-core, notebook and frontend build were executed and tested locally.

## Data Flow (Research -> Production)

1. Researcher explores in `notebooks/` using cached free data (`notebooks/data/` is gitignored).
2. Validated logic is promoted into `libs/quant-core/` with unit tests.
3. FastAPI endpoints expose backtest, risk and portfolio functions to clients. The current frontend only checks `/health`; the full dashboard is Phase 2.
4. Phase 3 will replace the placeholder Airflow tasks with real ingestion, signal recomputation and TimescaleDB writes.
5. Phase 4 adds experiment tracking and model registry usage in MLflow.
6. Phase 5 wires the LangGraph research-agent skeleton to `quant-core` and real data. Today its backtest node explicitly returns `not_implemented` and its risk node blocks execution.

## Design Decisions

- **Point-in-time universe:** membership is reconstructed from historical index-change dates, not today's constituents. Current free price data still misses many delisted tickers; this limitation is measured and reported in the Phase 1 research note.
- **One analytics implementation:** endpoints call `quant_core` directly; no duplicated metric formulas.
- **Explicit failure over fabricated output:** placeholder services say they are placeholders; research results report negative findings and data gaps.
- **Deployment options evaluated:** Railway is preferred for the MVP; FastAPI Cloud is a watchlist alternative; AWS is deferred for cost reasons; self-hosted Docker Compose remains the local/zero-lock-in option.

### Research / infra notes

- `quant_core` backtest convention: weights decided at date $t$ earn the next period's return (internal one-period shift); rows are normalised to `gross_leverage`; costs are $\sum_i |\Delta w_{i,t}| \times$ bps; the first return row is zero.
- The notebook uses data cached under `notebooks/data/`; re-running `notebooks/momentum_data.py` refreshes it.
