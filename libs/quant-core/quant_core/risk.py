"""Risk and performance metrics.

All annualization uses `periods_per_year` (252 for daily, 12 for monthly).
`risk_free` is an annualized rate (e.g. 0.04 for 4%).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _clean(returns: pd.Series) -> pd.Series:
    return pd.Series(returns, dtype=float).dropna()


def _periodic_rf(risk_free: float, periods_per_year: int) -> float:
    """Convert an annualized risk-free rate to a per-period rate."""
    if risk_free == 0.0:
        return 0.0
    return float((1.0 + risk_free) ** (1.0 / periods_per_year) - 1.0)


def var_historical(returns: pd.Series, confidence: float = 0.95) -> float:
    """Historical Value-at-Risk as a (typically negative) return threshold.

    E.g. -0.02 means the worst 5% of periods lost at least 2%.
    """
    r = _clean(returns)
    if r.empty:
        return 0.0
    return float(np.percentile(r, 100.0 * (1.0 - confidence)))


def cvar_historical(returns: pd.Series, confidence: float = 0.95) -> float:
    """Historical Conditional VaR (expected shortfall beyond VaR)."""
    r = _clean(returns)
    if r.empty:
        return 0.0
    var = var_historical(r, confidence)
    tail = r[r <= var]
    return float(tail.mean()) if not tail.empty else float(var)


def max_drawdown(equity_curve: pd.Series) -> float:
    """Maximum peak-to-trough drawdown (negative number, e.g. -0.35)."""
    eq = _clean(equity_curve)
    if eq.empty:
        return 0.0
    running_max = eq.cummax()
    drawdown = (eq - running_max) / running_max
    return float(drawdown.min())


def cagr(equity_curve: pd.Series, periods_per_year: int = 252) -> float:
    """Compound annual growth rate from an equity curve."""
    eq = _clean(equity_curve)
    if len(eq) < 2 or eq.iloc[0] <= 0 or eq.iloc[-1] <= 0:
        return 0.0
    years = (len(eq) - 1) / periods_per_year
    if years <= 0:
        return 0.0
    return float((eq.iloc[-1] / eq.iloc[0]) ** (1.0 / years) - 1.0)


def annualized_volatility(returns: pd.Series, periods_per_year: int = 252) -> float:
    """Annualized standard deviation of returns."""
    r = _clean(returns)
    if len(r) < 2:
        return 0.0
    return float(r.std(ddof=1) * np.sqrt(periods_per_year))


def sharpe_ratio(
    returns: pd.Series,
    periods_per_year: int = 252,
    risk_free: float = 0.0,
) -> float:
    """Annualized Sharpe ratio using excess returns over the risk-free rate."""
    r = _clean(returns)
    if len(r) < 2:
        return 0.0
    excess = r - _periodic_rf(risk_free, periods_per_year)
    sd = excess.std(ddof=1)
    if not np.isfinite(sd) or sd == 0:
        return 0.0
    return float(excess.mean() / sd * np.sqrt(periods_per_year))


def sortino_ratio(
    returns: pd.Series,
    periods_per_year: int = 252,
    risk_free: float = 0.0,
    target_return: float = 0.0,
) -> float:
    """Annualized Sortino ratio.

    Downside deviation is sqrt(mean(min(excess - target, 0)^2)) over *all*
    periods (not the std of only the negative observations).
    `target_return` is a per-period minimum acceptable return (default 0).
    """
    r = _clean(returns)
    if len(r) < 2:
        return 0.0
    excess = r - _periodic_rf(risk_free, periods_per_year)
    downside = np.minimum(excess.to_numpy() - target_return, 0.0)
    downside_dev = float(np.sqrt(np.mean(downside ** 2)))
    if not np.isfinite(downside_dev) or downside_dev == 0:
        return 0.0
    return float(excess.mean() / downside_dev * np.sqrt(periods_per_year))


def t_statistic(returns: pd.Series) -> float:
    """t-statistic for the mean return being different from zero."""
    r = _clean(returns)
    if len(r) < 2:
        return 0.0
    sd = r.std(ddof=1)
    if not np.isfinite(sd) or sd == 0:
        return 0.0
    return float(r.mean() / sd * np.sqrt(len(r)))


def alpha_beta(
    returns: pd.Series,
    benchmark_returns: pd.Series,
    periods_per_year: int = 252,
    risk_free: float = 0.0,
) -> dict:
    """CAPM regression of strategy excess returns on benchmark excess returns.

    Returns annualized alpha, beta, and R-squared.
    """
    df = pd.concat(
        {"strategy": _clean(returns), "benchmark": _clean(benchmark_returns)}, axis=1
    ).dropna()
    if len(df) < 2:
        return {"alpha": 0.0, "beta": 0.0, "r_squared": 0.0}
    rf = _periodic_rf(risk_free, periods_per_year)
    strat = df["strategy"] - rf
    bench = df["benchmark"] - rf
    var_b = bench.var(ddof=1)
    if not np.isfinite(var_b) or var_b == 0:
        return {"alpha": 0.0, "beta": 0.0, "r_squared": 0.0}
    beta = float(strat.cov(bench) / var_b)
    alpha_period = float(strat.mean() - beta * bench.mean())
    alpha_annual = (1.0 + alpha_period) ** periods_per_year - 1.0
    corr = strat.corr(bench)
    r_squared = float(corr ** 2) if np.isfinite(corr) else 0.0
    return {"alpha": float(alpha_annual), "beta": beta, "r_squared": r_squared}
