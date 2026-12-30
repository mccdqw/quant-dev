# Deployment: Railway

Railway is the preferred deployment target for the MVP: it supports Dockerfile services and managed PostgreSQL/Redis, and can host the FastAPI backend and static/frontend separately. The repository has not been deployed to Railway yet; the steps below describe the intended setup.

## Backend service

1. Create a Railway project and add a service pointing at this repository.
2. Set the service root / build context to the repository root so the backend Dockerfile can install `libs/quant-core`:
   - Dockerfile: `platforms/quant-platform/backend/Dockerfile`
   - Build context: repository root
3. Add a PostgreSQL plugin (and Redis if needed) and set environment variables:
   - `DATABASE_URL` (from the Railway PostgreSQL plugin)
   - `REDIS_URL` (if using Redis)
   - `MLFLOW_TRACKING_URI` (if an MLflow service is deployed)
   - `CORS_ORIGINS` (JSON array of allowed frontend origins)
   - `ENVIRONMENT=production`
4. Railway injects `PORT`; the current Dockerfile command hard-codes port 8000. Either expose 8000 as the service's target port / generate a public domain for it, or update the start command to use `${PORT}`.
5. Health check: `GET /health`.

## Frontend service

- The current frontend Dockerfile is a **development server** (`npm run dev`, port 3000) and is suitable for local compose, not ideal for production.
- For a Railway deployment, either build a static bundle (`npm ci && npm run build`) and serve `dist/` from a static host/CDN, or add a production Dockerfile (e.g. nginx) in Phase 2.
- Set `VITE_API_URL` to the public backend URL at build time.

## Alternatives

- **FastAPI Cloud** ([fastapicloud.com](https://fastapicloud.com/)) — managed FastAPI hosting; requires the backend package to be deployable from a suitable root (install `libs/quant-core` as part of the build).
- **VPS + Docker Compose** — run the root `docker-compose.yml` on any small VPS. The compose stack includes TimescaleDB, Redis, MLflow, backend and frontend.
- **AWS later** — avoid EKS/SageMaker initially for cost control.

## Notes

- `docker-compose.yml` at the repo root defines `db`, `redis`, `mlflow`, `backend` and `frontend`. Backend build context is the repo root; frontend build context is `platforms/quant-platform/frontend`.
- `docker-compose.airflow.yml` is a separate optional local stack for Airflow; Airflow is not part of the minimal Railway MVP.
- `railway.json` / `Procfile` are not present; service configuration is expected to be set in the Railway dashboard.
- Compose files have not been runtime-tested in this environment (Docker unavailable), so verify builds locally or in Railway logs before relying on them.
