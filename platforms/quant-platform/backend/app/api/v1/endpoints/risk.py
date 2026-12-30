"""Risk endpoints (Phase 1 skeleton).

Connects to libs/quant-core.risk for VaR/CVaR, drawdown, Sharpe/Sortino.
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/metrics", summary="Portfolio risk metrics")
def risk_metrics():
    """Placeholder: return VaR, CVaR, max drawdown, Sharpe, Sortino."""
    return {"message": "Risk endpoint wired up. Connect quant-core.risk next."}