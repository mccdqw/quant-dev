"""Risk metrics endpoint connected to quant-core."""

from fastapi import APIRouter

from app.schemas.risk import RiskMetricsRequest
from app.services import quant_service

router = APIRouter()


@router.post("/metrics", summary="Risk and performance metrics for a return series")
def risk_metrics(payload: RiskMetricsRequest):
    return quant_service.run_risk_metrics(payload)
