# Quant Dev Portfolio

A full-stack quantitative development portfolio covering alpha research, portfolio construction, risk management, data engineering, MLOps, and GenAI agent workflows.

## Vision

Support researchers and prototype/deliver systematic investment strategies across equities, fixed income, and alternatives. Provide impact solutions on:

- **Alpha research** — signal generation, IC/IR analysis, time-series forecasting, anomaly detection
- **Portfolio construction** — mean-variance, risk parity, Black-Litterman, hierarchical risk parity (SciPy / cvxpy; Gurobi/CPLEX compatible)
- **Risk management** — VaR/CVaR, drawdown, stress testing, exposure limits
- **MLOps** — experiment tracking (MLflow), model versioning, containerized training/inference
- **GenAI agents** — LangGraph/LangChain multi-agent orchestration with tool use, monitoring, and eval
- **Data pipelines** — Airflow DAGs, event-driven workflows, SQL + NoSQL + graph storage

## Repository Layout

```
quant-dev/
├── platforms/quant-platform/   # FastAPI backend + React frontend (full-stack template)
├── libs/quant-core/            # pip-installable quant library (backtest, risk, portfolio)
├── services/data-pipeline/     # Airflow DAGs + ETL
├── services/ml-service/        # Forecasting / anomaly detection + MLflow
├── services/agent-service/     # LangGraph quant research agents
├── infra/                      # Terraform, K8s, Docker
├── docs/                       # Architecture decisions + runbooks
└── notebooks/                  # Alpha research (organized by asset class/strategy)
```

## Tech Stack (Cloud-Agnostic, Cost-Conscious)

| Layer | Tooling |
|-------|---------|
| Backend API | FastAPI, SQLAlchemy, PostgreSQL, Redis |
| Frontend | React (from [fastapi full-stack template](https://github.com/fastapi/full-stack-fastapi-template)) |
| Quant core | pandas, NumPy, SciPy, cvxpy, statsmodels |
| Optimization | SciPy / cvxpy (free); Gurobi / CPLEX (free academic); Axioma (enterprise) |
| Databases | PostgreSQL + TimescaleDB (time series), Redis (cache/events), Neo4j (optional graph) |
| Orchestration | Apache Airflow |
| ML / MLOps | MLflow (self-hosted), scikit-learn, PyTorch |
| GenAI agents | LangGraph, LangChain, LangSmith / LangFuse (tracing & eval) |
| DevOps | Docker, docker-compose, GitHub Actions, Terraform, Prometheus + Grafana |
| Cloud / Deploy | Railway (preferred), AWS free tier (Lambda, S3, EC2), FastAPI Cloud |

## Local Development

```bash
# Start the local dev stack (Postgres, Redis, MLflow, FastAPI)
docker compose up -d

# Install quant-core locally
cd libs/quant-core && pip install -e .

# Run the backend
cd platforms/quant-platform/backend && uvicorn app.main:app --reload
```

## Deployment Options

- **Railway** — `railway up` from repo root; PostgreSQL + Redis add-ons available; FastAPI-native
- **FastAPI Cloud** — [fastapicloud.com](https://fastapicloud.com/) — managed FastAPI hosting
- **AWS** — Lambda, S3, EC2 (free tier); avoid EKS/SageMaker until needed for cost control
- **Self-hosted** — Docker Compose on any VPS; Terraform for IaC

## Roadmap

1. **Phase 1** — Quant research core: backtester, risk metrics, portfolio construction
2. **Phase 2** — Full-stack platform: FastAPI + React research portal
3. **Phase 3** — Data pipeline: Airflow DAGs, market data ingestion, event-driven signals
4. **Phase 4** — ML + MLOps: forecasting, anomaly detection, MLflow tracking
5. **Phase 5** — GenAI agents: LangGraph multi-agent research/risk/execution system

## License

MIT License — see [LICENSE](LICENSE).