"""Portfolio construction endpoints connected to quant-core."""

from fastapi import APIRouter, HTTPException

from app.schemas.portfolio import WeightsRequest, WeightsResponse
from app.services import quant_service

router = APIRouter()


@router.post(
    "/weights",
    response_model=WeightsResponse,
    summary="Rank a cross-sectional signal into long/short weights",
)
def portfolio_weights(payload: WeightsRequest):
    try:
        return quant_service.run_portfolio_weights(payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
