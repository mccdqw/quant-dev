"""Backtest endpoints connected to quant-core."""

from fastapi import APIRouter, HTTPException

from app.schemas.backtest import MomentumBacktestRequest, PriceBacktestRequest
from app.services import quant_service

router = APIRouter()


@router.post("/run", summary="Backtest explicit price and target-weight matrices")
def run_price_backtest(payload: PriceBacktestRequest):
    try:
        return quant_service.run_price_backtest(payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post(
    "/momentum",
    summary="Backtest cross-sectional momentum on tickers (yfinance data)",
)
def run_momentum_backtest(payload: MomentumBacktestRequest):
    try:
        return quant_service.run_momentum_backtest(payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:  # market data failures
        raise HTTPException(
            status_code=502, detail=f"Market data or backtest error: {exc}"
        ) from exc
