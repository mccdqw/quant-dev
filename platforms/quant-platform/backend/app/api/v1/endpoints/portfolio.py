"""Portfolio construction endpoints (Phase 1 skeleton).

Connects to quant-core for mean-variance, risk parity, Black-Litterman, HRP.
"""

from fastapi import APIRouter

router = APIRouter()


@router.post("/optimize", summary="Optimize portfolio weights")
def optimize():
    """Placeholder: accept expected returns + covariance, return optimal weights."""
    return {"message": "Portfolio endpoint wired up. Connect quant-core.portfolio next."}