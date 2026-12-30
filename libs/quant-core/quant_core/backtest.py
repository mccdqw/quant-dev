"""Vectorized target-weight backtester.

Conventions
-----------
* `weights` are target portfolio weights *decided at* each index date
  (e.g. a month-end). The return over the following period is earned using
  those weights, so weights are shifted by one period internally.
* Each weight row is rescaled so gross exposure equals `gross_leverage`
  (sum of |weights| = gross_leverage), which prevents accidental N-times
  leverage from raw +/-1 signals.
* Transaction costs are charged on turnover: sum(|w_t - w_{t-1}|) per period
  times `transaction_cost_bps` (one-way cost in bps per dollar traded).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from quant_core.risk import (
    annualized_volatility,
    cagr,
    max_drawdown,
    sharpe_ratio,
    sortino_ratio,
    t_statistic,
)


def run_backtest(
    prices: pd.DataFrame,
    weights: pd.DataFrame,
    initial_capital: float = 1_000_000.0,
    transaction_cost_bps: float = 0.0,
    periods_per_year: int = 252,
    risk_free: float = 0.0,
    gross_leverage: float = 1.0,
) -> dict:
    """Run a vectorized backtest of target weights on a price panel.

    Parameters
    ----------
    prices : pd.DataFrame
        Asset prices indexed by date, columns are tickers.
    weights : pd.DataFrame
        Target weights decided at each date (same columns as prices).
        A weight computed on date t earns the return from t to t+1.
    initial_capital : float
        Starting portfolio value.
    transaction_cost_bps : float
        One-way cost in basis points per dollar traded.
    periods_per_year : int
        252 for daily data, 12 for monthly data.
    risk_free : float
        Annualized risk-free rate used in Sharpe/Sortino.
    gross_leverage : float
        Target sum of absolute weights per row (default 1.0).

    Returns
    -------
    dict
        equity_curve, returns, gross_returns, turnover, avg_turnover,
        annualized_turnover, total_return, cagr, annualized_volatility,
        sharpe, sortino, max_drawdown, t_stat
    """
    if prices.empty or weights.empty:
        raise ValueError("prices and weights must be non-empty")
    if gross_leverage <= 0:
        raise ValueError("gross_leverage must be > 0")
    if transaction_cost_bps < 0:
        raise ValueError("transaction_cost_bps must be >= 0")

    prices = prices.copy().sort_index().astype(float)
    weights = weights.copy().sort_index().astype(float)

    common_cols = prices.columns.intersection(weights.columns)
    if len(common_cols) == 0:
        raise ValueError("prices and weights share no columns")
    common_idx = prices.index.intersection(weights.index)
    if len(common_idx) < 2:
        raise ValueError("prices and weights need at least two common dates")

    prices = prices.loc[common_idx, common_cols]
    weights = weights.loc[common_idx, common_cols]

    # Normalize each row to the target gross leverage (zero rows stay zero).
    gross = weights.abs().sum(axis=1)
    scale = gross_leverage / gross.replace(0.0, np.nan)
    weights = weights.mul(scale, axis=0).fillna(0.0)

    asset_returns = prices.pct_change().fillna(0.0)

    # Weights decided at t are held during the period ending at t+1.
    held = weights.shift(1).fillna(0.0)
    gross_returns = (held * asset_returns).sum(axis=1)

    # Turnover at period t = |held_t - held_{t-1}| (starting from cash).
    previous = held.shift(1).fillna(0.0)
    trades = (held - previous).abs().sum(axis=1)

    costs = trades * (transaction_cost_bps / 10_000.0)
    net_returns = gross_returns - costs

    equity_curve = initial_capital * (1.0 + net_returns).cumprod()

    return {
        "equity_curve": equity_curve,
        "returns": net_returns,
        "gross_returns": gross_returns,
        "turnover": trades,
        "avg_turnover": float(trades.mean()),
        "annualized_turnover": float(trades.mean() * periods_per_year),
        "total_return": float(equity_curve.iloc[-1] / initial_capital - 1.0),
        "cagr": cagr(equity_curve, periods_per_year=periods_per_year),
        "annualized_volatility": annualized_volatility(
            net_returns, periods_per_year=periods_per_year
        ),
        "sharpe": sharpe_ratio(
            net_returns, periods_per_year=periods_per_year, risk_free=risk_free
        ),
        "sortino": sortino_ratio(
            net_returns, periods_per_year=periods_per_year, risk_free=risk_free
        ),
        "max_drawdown": max_drawdown(equity_curve),
        "t_stat": t_statistic(net_returns),
    }
