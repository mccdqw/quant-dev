"""Signal evaluation: information coefficient and quantile sorts."""

from __future__ import annotations

import numpy as np
import pandas as pd

from quant_core.risk import t_statistic


def forward_returns(
    monthly_prices: pd.DataFrame, horizon_months: int = 1
) -> pd.DataFrame:
    """Forward simple returns: P_{t+h} / P_t - 1 (for signal testing only)."""
    if horizon_months < 1:
        raise ValueError("horizon_months must be >= 1")
    return monthly_prices.shift(-horizon_months) / monthly_prices - 1.0


def information_coefficient(
    signal: pd.DataFrame, forward_returns: pd.DataFrame
) -> pd.Series:
    """Monthly cross-sectional Spearman rank correlation (signal vs forward returns)."""
    common_idx = signal.index.intersection(forward_returns.index)
    s = signal.loc[common_idx]
    f = forward_returns.loc[common_idx]
    common_cols = s.columns.intersection(f.columns)
    s = s[common_cols]
    f = f[common_cols]
    ic = s.corrwith(f, axis=1, method="spearman")
    return ic.dropna()


def ic_summary(ic: pd.Series) -> dict:
    """Summary statistics for a series of monthly IC values."""
    ic = pd.Series(ic, dtype=float).dropna()
    n = len(ic)
    if n == 0:
        return {
            "mean_ic": 0.0,
            "ic_std": 0.0,
            "ic_t_stat": 0.0,
            "pct_positive": 0.0,
            "n_months": 0,
        }
    mean_ic = float(ic.mean())
    std_ic = float(ic.std(ddof=1)) if n > 1 else 0.0
    t_stat = float(mean_ic / std_ic * np.sqrt(n)) if std_ic > 0 else 0.0
    return {
        "mean_ic": mean_ic,
        "ic_std": std_ic,
        "ic_t_stat": t_stat,
        "pct_positive": float((ic > 0).mean()),
        "n_months": n,
    }


def quintile_returns(
    signal: pd.DataFrame,
    forward_returns: pd.DataFrame,
    n_quantiles: int = 5,
) -> pd.DataFrame:
    """Equal-weighted forward returns of quantile buckets formed on `signal`.

    Bucket 1 = lowest signal, bucket n = highest signal. For each month,
    assets with a valid signal are ranked cross-sectionally and split into
    `n_quantiles` groups; the bucket return is the equal-weighted average of
    the available forward returns in that group.
    """
    if n_quantiles < 2:
        raise ValueError("n_quantiles must be >= 2")
    common_idx = signal.index.intersection(forward_returns.index)
    common_cols = signal.columns.intersection(forward_returns.columns)
    s = signal.loc[common_idx, common_cols].astype(float)
    f = forward_returns.loc[common_idx, common_cols].astype(float)

    ranks = s.rank(axis=1, pct=True, method="average")
    buckets = np.ceil(ranks * n_quantiles).clip(1, n_quantiles)

    data = {}
    for q in range(1, n_quantiles + 1):
        selected = f.where(buckets == q)
        data[f"Q{q}"] = selected.mean(axis=1)
    return pd.DataFrame(data).dropna(how="all")


def quintile_summary(quintile_rets: pd.DataFrame) -> dict:
    """Mean returns per quantile plus the top-minus-bottom spread."""
    means = {col: float(val) for col, val in quintile_rets.mean().items()}
    spread = quintile_rets.iloc[:, -1] - quintile_rets.iloc[:, 0]
    return {
        "mean_returns": means,
        "spread_mean": float(spread.mean()),
        "spread_t_stat": float(t_statistic(spread)),
    }
