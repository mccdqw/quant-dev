"""Vectorized backtester for equity signals.

Phase 1 skeleton. Accepts price DataFrame and signal DataFrame (-1, 0, 1),
simulates daily rebalancing with transaction costs, returns equity curve
and performance metrics.
"""

from __future__ import annotations

import pandas as pd


def run_backtest(
    prices: pd.DataFrame,
    signals: pd.DataFrame,
    initial_capital: float = 1_000_000.0,
    transaction_cost_bps: float = 1.0,
) -> dict:
    """Run a simple daily rebalanced backtest.

    Parameters
    ----------
    prices : pd.DataFrame
        Asset prices indexed by date, columns are tickers.
    signals : pd.DataFrame
        Target positions (-1 to 1) indexed by date, columns are tickers.
    initial_capital : float
        Starting cash.
    transaction_cost_bps : float
        One-way transaction cost in basis points of traded notional.

    Returns
    -------
    dict
        equity_curve, returns, turnover, total_return, sharpe, max_drawdown
    """
    # Align
    prices, signals = prices.align(signals, join="inner", axis=0)

    # Daily returns of assets
    asset_returns = prices.pct_change().fillna(0.0)

    # Position from previous day's signal (look-ahead bias avoided)
    positions = signals.shift(1).fillna(0.0)

    # Portfolio daily return
    portfolio_returns = (positions * asset_returns).sum(axis=1)

    # Turnover: sum of abs(position change) per day
    trades = positions.diff().abs().sum(axis=1)
    turnover = trades.mean()

    # Transaction costs
    costs = trades * (transaction_cost_bps / 10_000.0)
    portfolio_returns_net = portfolio_returns - costs

    # Equity curve
    equity_curve = initial_capital * (1.0 + portfolio_returns_net).cumprod()

    # Metrics
    total_return = equity_curve.iloc[-1] / initial_capital - 1.0
    periods_per_year = 252
    sharpe = (
        (portfolio_returns_net.mean() / portfolio_returns_net.std())
        * (periods_per_year ** 0.5)
        if portfolio_returns_net.std() > 0
        else 0.0
    )
    running_max = equity_curve.cummax()
    drawdown = (equity_curve - running_max) / running_max
    max_drawdown = drawdown.min()

    return {
        "equity_curve": equity_curve,
        "returns": portfolio_returns_net,
        "turnover": turnover,
        "total_return": total_return,
        "sharpe": sharpe,
        "max_drawdown": max_drawdown,
    }