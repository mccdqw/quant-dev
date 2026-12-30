# Quant Dev Portfolio

A quantitative development portfolio built around one end-to-end research result: a point-in-time, cost-aware study of cross-sectional momentum in the S&P 500, backed by a tested quant library, a FastAPI research API, and a small React frontend shell.

The project is deliberately local-first and free-data-first. It favours honest, reproducible results over impressive-looking backtests — including when the result is negative.

## Phase 1 research result

**Question:** Does classic 12-1 cross-sectional momentum still earn a reliable premium among S&P 500 stocks once we use actual point-in-time membership, realistic costs, and a strict out-of-sample holdout?

**Short answer:** Not in this sample. The 2010–2021 design period shows essentially no signal; the 2022–2024 holdout is slightly more favourable but statistically insignificant. A material data-coverage caveat applies.

| Design sample (Feb 2010 – Dec 2021, 143 months, 10 bps costs) | CAGR | Volatility | Sharpe | Max drawdown | Alpha vs SPY |
|---|---:|---:|---:|---:|---:|
| 12-1 long-only (top quintile) | 14.39% | 14.86% | 1.01 | −22.50% | −0.28%/yr (t −0.15) |
| 12-1 long-short (20/20) | −1.89% | 7.91% | −0.17 | −24.99% | +1.78%/yr (t 0.78) |
| Equal-weight S&P 500 universe | 15.93% | 15.44% | 1.05 | −26.96% | −0.57%/yr (t −0.51) |
| SPY (buy & hold) | 15.33% | 13.78% | 1.12 | −19.45% | — |

| Holdout (Jan 2022 – Dec 2024, 36 months, 10 bps) | CAGR | Volatility | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|
| 12-1 long-only (top quintile) | 10.46% | 19.01% | 0.48 | −15.79% |
| 12-1 long-short (20/20) | 3.64% | 7.24% | 0.38 | −8.39% |
| Equal-weight S&P 500 universe | 6.75% | 18.56% | 0.35 | −18.00% |
| SPY (buy & hold) | 11.29% | 17.40% | 0.58 | −20.25% |

Key diagnostics:

- **Signal:** design mean rank IC −0.001 (t = −0.08 over 143 months); holdout mean IC +0.024 (t = 0.69 over 36 months). Design Q5−Q1 spread −0.13%/month (t = −0.34); holdout +0.56%/month (t = 0.80).
- **Costs:** about 0.5 monthly turnover; moving from 0 to 20 bps cuts long-only CAGR from 15.08% to 13.71%. The long-short factor loses money even at zero cost.
- **Robustness:** sub-period IC flips from +0.026 (2010–2015) to −0.029 (2016–2021); 6-1, 9-1, risk-adjusted and residual momentum all fail to beat SPY's design Sharpe. The best of 12 grid cells (9-1 lookback, 3-month hold) had a 1.15 in-sample Sharpe but only 0.49 on the holdout. All 15 tested configurations are logged; deflated Sharpe is reported.
- **2020 crash:** the long-short book returned −3.13% in 2020 with a −13.78% intra-year month-end drawdown; November 2020 alone was −9.8%.
- **Data caveat (important):** membership is point-in-time, but Yahoo price history covers only **78.0% of 2010–2024 S&P 500 member-months** (61% minimum in 2010; ~95% by 2024; 276 of 872 historic tickers missing, mostly delisted/acquired). This is not a survivorship-free backtest; see the research note for the full discussion.

**Read more:**
- Research note: [`docs/research/momentum-sp500.md`](docs/research/momentum-sp500.md)
- Executed notebook: [`notebooks/01_momentum_research.ipynb`](notebooks/01_momentum_research.ipynb)
- Outputs: [`notebooks/results/`](notebooks/results/) (CSV) and [`notebooks/figures/`](notebooks/figures/) (PNG)

![Design-sample growth of $1 and drawdown](notebooks/figures/fig1_design_cumulative.png)

## What is implemented

| Area | Status | Where |
|---|---|---|
| Quant research library: momentum / risk-adjusted / residual signals, IC and quintile evaluation, portfolio weights, cost-aware backtester, risk and performance metrics, point-in-time universe panel | **Implemented and tested** (31 unit tests) | `libs/quant-core/` |
| Phase 1 momentum study: point-in-time S&P 500 membership, cached Yahoo prices, 12-1 baselines, robustness, holdout, trial log, figures | **Implemented and executed** | `notebooks/` |
| FastAPI research API: `/backtest/run`, `/backtest/momentum`, `/risk/metrics`, `/portfolio/weights`, `/health` | **Implemented and tested** (6 API tests) | `platforms/quant-platform/backend/` |
| React + Vite frontend | **Minimal health-check shell**; full research dashboard is still Phase 2 | `platforms/quant-platform/frontend/` |
| Local Docker Compose stack: TimescaleDB, Redis, MLflow, backend, frontend | **Written; not runtime-tested here** (no Docker available in the dev environment) | `docker-compose.yml` |
| Airflow: compose definition + Dockerfile + placeholder DAG | **Scaffolded, not yet wired to real ingestion** | `docker-compose.airflow.yml`, `services/data-pipeline/` |
| ML / agent services | **Early stubs** (honest placeholder agent with no fabricated metrics) | `services/ml-service/`, `services/agent-service/` |
| CI: quant-core tests, backend tests, frontend build | **Configured** | `.github/workflows/ci.yml` |

## Repository layout

```
quant-dev/
├── libs/quant-core/                  # pip-installable research library + tests
├── notebooks/
│   ├── 01_momentum_research.ipynb    # executed Phase 1 study
│   ├── momentum_data.py              # PIT membership + price download/cache helpers
│   ├── figures/                      # generated PNG figures
│   └── results/                      # generated CSV result tables
├── platforms/quant-platform/
│   ├── backend/                      # FastAPI service, schemas, quant_core wiring, tests
│   └── frontend/                     # React + Vite shell, Dockerfile, lockfile
├── services/
│   ├── data-pipeline/                # Airflow DAG scaffold
│   ├── ml-service/                   # ML service stub
│   └── agent-service/                # LangGraph research-agent stub
├── infra/                            # Dockerfiles + Terraform placeholder
├── docs/
│   ├── architecture.md               # Service boundaries and data flow
│   ├── deployment-railway.md         # Railway/VPS deployment notes
│   └── research/momentum-sp500.md    # Phase 1 research note
├── docker-compose.yml                # Local core stack
├── docker-compose.airflow.yml        # Optional local Airflow stack
└── .github/workflows/ci.yml          # CI pipeline
```

## Quickstart (local, no Docker required)

Requires Python 3.11+ and Node 20.19+ (or 22+).

```bash
# 1. Python environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e "libs/quant-core[dev,data]"

# 2. Run tests
pytest libs/quant-core/tests platforms/quant-platform/backend/tests -q

# 3. Reproduce the research (downloads/caches free data under notebooks/data/)
python notebooks/momentum_data.py
jupyter nbconvert --to notebook --execute notebooks/01_momentum_research.ipynb --inplace

# 4. Run the API
cd platforms/quant-platform/backend
uvicorn app.main:app --reload          # http://localhost:8000/docs

# 5. Run the frontend shell (new terminal)
cd platforms/quant-platform/frontend
npm ci
npm run dev                            # http://localhost:3000
```

The backend reads environment variables such as `CORS_ORIGINS` (defaults include `http://localhost:3000` and `http://localhost:8000`) — see `.env.example`. To run the full local stack with databases and MLflow: `docker compose up -d` (requires Docker; untested in this environment). Airflow can be started separately with `docker compose -f docker-compose.airflow.yml up -d`.

### API endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Service health check |
| `POST` | `/api/v1/backtest/run` | Backtest explicit price and target-weight matrices |
| `POST` | `/api/v1/backtest/momentum` | Backtest cross-sectional momentum on tickers via yfinance |
| `POST` | `/api/v1/risk/metrics` | Historical VaR/CVaR, volatility, Sharpe, Sortino, max drawdown, t-statistic |
| `POST` | `/api/v1/portfolio/weights` | Rank a signal into long-only or long-short weights |

## Tech stack

| Layer | Tooling |
|---|---|
| Research / quant core | Python, pandas, NumPy, SciPy, matplotlib, nbclient / Jupyter |
| Backend API | FastAPI, Pydantic, uvicorn |
| Frontend | React, Vite (minimal shell today; full dashboard planned) |
| Data / orchestration | Apache Airflow (scaffold), PostgreSQL/TimescaleDB, Redis (compose) |
| MLOps | MLflow (compose), scikit-learn / PyTorch planned |
| Agents | LangGraph / LangChain planned (stub present) |
| CI / DevOps | GitHub Actions, Docker, docker-compose, Terraform placeholder |
| Deployment target | Railway preferred; FastAPI Cloud or VPS as alternatives; AWS later |

## Roadmap

1. **Phase 0 — Scaffold and hygiene:** repo structure, compose files, CI, fixed quant-core / backend / frontend baseline. **Done.**
2. **Phase 1 — Quant research core:** tested signals, evaluation, portfolio construction, backtester and risk metrics; executed point-in-time momentum study with honest limitations. **Done.** The data-coverage gap (78% of member-months) is the main known weakness; delisting-complete data is the next research upgrade.
3. **Phase 2 — Research platform:** FastAPI endpoints wired to quant-core are done; remaining work is a full React dashboard (run backtests, inspect metrics, charts) and Postgres persistence. **In progress.**
4. **Phase 3 — Data pipeline:** Airflow compose/Dockerfile and placeholder DAG exist; real ingestion and scheduling are next. **Scaffolded.**
5. **Phase 4 — ML + MLOps:** MLflow service in compose; model training and experiment tracking not yet built. **Early.**
6. **Phase 5 — GenAI agents:** LangGraph multi-agent research/risk workflow. **Stub only.**

## License

MIT — see [LICENSE](LICENSE).
