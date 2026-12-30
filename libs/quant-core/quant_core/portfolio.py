"""Portfolio construction from cross-sectional signals."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd


def _set_row_weights(
    weights: pd.DataFrame,
    dt,
    ranked: pd.Series,
    n_long: int,
    n_short: int,
    gross_leverage: float,
) -> None:
    """Assign equal weights within long/short legs for one date."""
    n_available = len(ranked)
    if n_long <= 0 or n_available < n_long:
        return
    if n_short <= 0:
        longs = ranked.index[:n_long]
        weights.loc[dt, longs] = gross_leverage / n_long
        return

    if n_available < n_long + n_short:
        return
    longs = ranked.index[:n_long]
    shorts = ranked.index[-n_short:]
    if set(longs) & set(shorts):
        return
    weights.loc[dt, longs] = (gross_leverage / 2.0) / n_long
    weights.loc[dt, shorts] = -(gross_leverage / 2.0) / n_short


def rank_weights(
    signal: pd.DataFrame,
    n_long: int,
    n_short: int = 0,
    gross_leverage: float = 1.0,
) -> pd.DataFrame:
    """Equal-weight the top `n_long` names (and optionally short bottom `n_short`).

    Long-only: each long gets gross_leverage / n_long.
    Long-short: each leg gets gross_leverage / 2 total, split equally.
    Rows with too few valid names stay all-zero.
    """
    if n_long <= 0 or n_short < 0:
        raise ValueError("n_long must be > 0 and n_short >= 0")
    if gross_leverage <= 0:
        raise ValueError("gross_leverage must be > 0")

    weights = pd.DataFrame(0.0, index=signal.index, columns=signal.columns)
    for dt, row in signal.iterrows():
        ranked = row.dropna().sort_values(ascending=False, kind="stable")
        _set_row_weights(weights, dt, ranked, n_long, n_short, gross_leverage)
    return weights


def quantile_weights(
    signal: pd.DataFrame,
    long_quantile: float = 0.2,
    short_quantile: float = 0.0,
    gross_leverage: float = 1.0,
) -> pd.DataFrame:
    """Long the top quantile and optionally short the bottom quantile each month.

    Quantile sizes are computed per date from the number of valid signals:
    n_long = ceil(n_valid * long_quantile).
    """
    if not 0 < long_quantile <= 1:
        raise ValueError("long_quantile must be in (0, 1]")
    if not 0 <= short_quantile <= 1:
        raise ValueError("short_quantile must be in [0, 1]")
    if gross_leverage <= 0:
        raise ValueError("gross_leverage must be > 0")

    weights = pd.DataFrame(0.0, index=signal.index, columns=signal.columns)
    for dt, row in signal.iterrows():
        ranked = row.dropna().sort_values(ascending=False, kind="stable")
        n_valid = len(ranked)
        if n_valid == 0:
            continue
        n_long = max(1, math.ceil(n_valid * long_quantile))
        n_short = max(1, math.ceil(n_valid * short_quantile)) if short_quantile > 0 else 0
        _set_row_weights(weights, dt, ranked, n_long, n_short, gross_leverage)
    return weights


def equal_weight_weights(signal: pd.DataFrame, gross_leverage: float = 1.0) -> pd.DataFrame:
    """Benchmark: equal weight across all names with a valid signal each month."""
    if gross_leverage <= 0:
        raise ValueError("gross_leverage must be > 0")
    valid = signal.notna()
    counts = valid.sum(axis=1)
    weights = valid.astype(float).div(counts.replace(0, np.nan), axis=0) * gross_leverage
    return weights.fillna(0.0)
