"""Risk metrics: VaR, CVaR, drawdown, Sharpe, Sortino."""

from __future__ import annotations

import numpy as np
import pandas as pd


def var_historical(returns: pd.Series, confidence: float = 0.95) -> float:
    """Historical Value-at-Risk (negative return threshold)."""
    if returns.empty:
        return 0.0
    return float(np.percentile(returns.dropna(), 100 * (1 - confidence)))


def cvar_historical(returns: pd.Series, confidence: float = 0.95) -> float:
    """Historical Conditional VaR (expected shortfall beyond VaR)."""
    if returns.empty:
        return 0.0
    var = var_historical(returns, confidence)
    tail = returns[returns <= var]
    return float(tail.mean()) if not tail.empty else var


def max_drawdown(equity_curve: pd.Series) -> float:
    """Maximum drawdown from peak."""
    running_max = equity_curve.cummax()
    drawdown = (equity_curve - running_max) / running_max
    return float(drawdown.min())


def sharpe_ratio(returns: pd.Series, periods_per_year: int = 252) -> float:
    """Annualized Sharpe ratio."""
    if returns.std() == 0:
        return 0.0
    return float((returns.mean() / returns.std()) * (periods_per_year ** 0.5))


def sortino_ratio(returns: pd.Series, periods_per_year: int = 252) -> float:
    """Annualized Sortino ratio (downside deviation only)."""
    downside = returns[returns < 0]
    if downside.empty or downside.std() == 0:
        return 0.0
    return float((returns.mean() / downside.std()) * (periods_per_year ** 0.5))