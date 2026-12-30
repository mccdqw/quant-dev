# Architecture Overview

## Deployment Options Evaluated

| Option | Pros | Cons | Status |
|--------|------|------|--------|
| Railway | FastAPI-native, cheap, PostgreSQL + Redis add-ons, `railway up` | Vendor lock-in (mild), limited free tier | Preferred for MVP |
| FastAPI Cloud (fastapicloud.com) | Managed FastAPI hosting | Newer platform, less community data | Watchlist |
| AWS (EC2, Lambda, S3) | Industry standard, SageMaker / Bedrock | Expensive, EKS/SageMaker costly | Later phases |
| Self-hosted (VPS + Docker Compose) | Zero lock-in, cheapest | Manual ops | Local dev |

## Local Stack (docker-compose)

- **db** — TimescaleDB (PostgreSQL + time-series extension)
- **redis** — Cache / Celery broker for Airflow
- **mlflow** — Experiment tracking & model registry
- **backend** — FastAPI API
- **frontend** — React dev server

## Service Boundaries

```
[React Frontend] --HTTP--> [FastAPI Backend]
                                     |
              +----------------------+----------------------+
              |                      |                    |
         [quant-core]            [mlflow]            [Airflow]
   (backtest, risk, portfolio)  (tracking, registry) (DAGs, ETL)
              |
         [LangGraph Agents]
   (researcher, risk, trader)
```

## Data Flow (Research → Production)

1. Researcher writes signal in Jupyter (`notebooks/`)
2. Signal promoted to `libs/quant-core` with unit tests
3. FastAPI endpoint exposes backtest + risk for the signal
4. Airflow DAG recomputes signal daily, writes to TimescaleDB
5. MLflow tracks any ML model used in signal generation
6. LangGraph agent can autonomously propose, backtest, risk-check, and simulate execution