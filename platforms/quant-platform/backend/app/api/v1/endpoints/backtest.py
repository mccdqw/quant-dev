"""Backtest endpoints (Phase 1 skeleton).

Connects to libs/quant-core.backtest for vectorized backtesting.
"""

from fastapi import APIRouter

router = APIRouter()


@router.post("/run", summary="Run a backtest")
def run_backtest():
    """Placeholder: accept signal + price data, return equity curve & metrics."""
    return {"message": "Backtest endpoint wired up. Connect quant-core.backtest next."}