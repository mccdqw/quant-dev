"""FastAPI application entrypoint for the quant research platform."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.endpoints import backtest, health, portfolio, risk
from app.core.config import settings

app = FastAPI(
    title="Quant Research Platform",
    description="Full-stack systematic investing: alpha research, portfolio construction, risk management",
    version="0.2.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/health", tags=["health"])

prefix = settings.api_v1_prefix
app.include_router(backtest.router, prefix=f"{prefix}/backtest", tags=["backtest"])
app.include_router(risk.router, prefix=f"{prefix}/risk", tags=["risk"])
app.include_router(portfolio.router, prefix=f"{prefix}/portfolio", tags=["portfolio"])


@app.get("/", tags=["root"])
def root():
    return {
        "service": "quant-research-platform",
        "version": "0.2.0",
        "status": "running",
        "docs": "/docs",
    }
