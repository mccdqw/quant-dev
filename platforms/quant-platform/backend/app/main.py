"""FastAPI application entrypoint for the quant research platform."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.endpoints import health, backtest, risk, portfolio
from app.core.config import settings

app = FastAPI(
    title="Quant Research Platform",
    description="Full-stack systematic investing: alpha research, portfolio construction, risk management",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS - tighten origins in production via settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health
app.include_router(health.router, prefix="/health", tags=["health"])

# Quant APIs
app.include_router(backtest.router, prefix="/api/v1/backtest", tags=["backtest"])
app.include_router(risk.router, prefix="/api/v1/risk", tags=["risk"])
app.include_router(portfolio.router, prefix="/api/v1/portfolio", tags=["portfolio"])


@app.get("/", tags=["root"])
def root():
    return {
        "service": "quant-research-platform",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs",
    }