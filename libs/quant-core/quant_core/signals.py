"""Alpha signal construction utilities.

All signals are computed at month-end using only information available up to
that month-end. A signal value at date t is the portfolio decision for the
*next* period; backtests apply it with a one-period lag.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def to_monthly_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Convert a daily price panel to month-end prices."""
    if not isinstance(prices, pd.DataFrame):
        raise TypeError("prices must be a pandas DataFrame")
    if prices.empty:
        return prices.copy()
    p = prices.copy()
    p.index = pd.to_datetime(p.index)
    p = p.sort_index()
    return p.resample("ME").last()


def momentum_signal(
    prices: pd.DataFrame,
    lookback_months: int = 12,
    skip_months: int = 1,
    vol_adjusted: bool = False,
) -> pd.DataFrame:
    """Cross-sectional momentum signal (e.g. 12-1).

    signal_t = P_{t-skip} / P_{t-lookback} - 1

    With the default 12-1 this is the return from 12 months ago to 1 month
    ago, skipping the most recent month to avoid short-term reversal.

    If `vol_adjusted`, the momentum return is divided by trailing volatility
    of monthly returns measured through t-skip (no look-ahead).
    """
    if lookback_months <= skip_months:
        raise ValueError("lookback_months must be greater than skip_months")
    if skip_months < 0:
        raise ValueError("skip_months must be non-negative")

    monthly = to_monthly_prices(prices)
    signal = monthly.shift(skip_months) / monthly.shift(lookback_months) - 1.0

    if vol_adjusted:
        monthly_returns = monthly.pct_change()
        vol = monthly_returns.shift(skip_months).rolling(lookback_months).std()
        signal = signal / vol.where(vol > 0)

    return signal.replace([np.inf, -np.inf], np.nan)


def residual_momentum_signal(
    prices: pd.DataFrame,
    market_prices: pd.DataFrame | pd.Series,
    lookback_months: int = 12,
    skip_months: int = 1,
    regression_window: int = 36,
) -> pd.DataFrame:
    """Residual momentum: momentum on returns stripped of market exposure.

    Each month, for every stock, estimate a rolling market-model regression
    (alpha + beta * market return) over the trailing `regression_window`
    months, then sum the residual returns over `lookback_months` ending at
    t-skip.
    """
    if lookback_months <= skip_months:
        raise ValueError("lookback_months must be greater than skip_months")

    monthly = to_monthly_prices(prices)
    if isinstance(market_prices, pd.Series):
        market_monthly = to_monthly_prices(market_prices.to_frame()).iloc[:, 0]
    else:
        market_monthly = to_monthly_prices(market_prices).iloc[:, 0]

    monthly = monthly.sort_index()
    market_monthly = market_monthly.sort_index().reindex(monthly.index)

    r = monthly.pct_change()
    m = market_monthly.pct_change()

    m_var = m.rolling(regression_window).var()
    m_mean = m.rolling(regression_window).mean()
    beta = r.rolling(regression_window).cov(m).div(m_var, axis=0)
    alpha = r.rolling(regression_window).mean().sub(
        beta.mul(m_mean, axis=0)
    )
    residuals = r.sub(alpha).sub(beta.mul(m, axis=0))

    signal = residuals.rolling(lookback_months).sum().shift(skip_months)
    return signal.replace([np.inf, -np.inf], np.nan)
