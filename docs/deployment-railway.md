# Deployment: Railway

Railway is a good fit for this stack: it supports Docker Compose, has managed
PostgreSQL + Redis add-ons, and deploys FastAPI services with `railway up`.

## Steps

1. Install the Railway CLI:
   ```bash
   npm i -g @railway/cli
   railway login
   ```

2. Initialize a project in the repo root:
   ```bash
   railway init
   ```

3. Add services:
   - PostgreSQL plugin
   - Redis plugin

4. Deploy:
   ```bash
   railway up
   ```

5. Set environment variables in the Railway dashboard:
   - `DATABASE_URL` (from PostgreSQL plugin)
   - `REDIS_URL` (from Redis plugin)
   - `MLFLOW_TRACKING_URI` (if self-hosting MLflow, or use managed)
   - `ENVIRONMENT=production`

## Notes

- The `docker-compose.yml` at repo root defines `db`, `redis`, `mlflow`, and `backend`.
- Railway can parse `docker-compose.yml` directly, or you can connect each service as a separate Railway service.
- FastAPI Cloud (`fastapicloud.com`) is an alternative managed FastAPI host if you prefer not to manage Docker yourself.