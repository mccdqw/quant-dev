import numpy as np
import pandas as pd
import pytest
from quant_core.risk import (
    alpha_beta,
    annualized_volatility,
    cagr,
    cvar_historical,
    max_drawdown,
    sharpe_ratio,
    sortino_ratio,
    t_statistic,
    var_historical,
)


def test_var_cvar_historical():
    r = pd.Series([-0.10, -0.05, 0.0, 0.02, 0.04])
    expected_var = float(np.percentile(r, 5))
    assert var_historical(r, 0.95) == pytest.approx(expected_var)
    assert cvar_historical(r, 0.95) == pytest.approx(-0.10)
    assert var_historical(pd.Series([], dtype=float)) == 0.0
    assert cvar_historical(pd.Series([], dtype=float)) == 0.0


def test_max_drawdown():
    eq = pd.Series([100.0, 120.0, 90.0, 110.0, 80.0])
    assert max_drawdown(eq) == pytest.approx(-1.0 / 3.0)


def test_cagr():
    eq = pd.Series([100.0, 110.0, 121.0])
    # 2 periods = 1 year if periods_per_year=2
    assert cagr(eq, periods_per_year=2) == pytest.approx(0.21)
    assert cagr(pd.Series([100.0]), periods_per_year=12) == 0.0


def test_annualized_volatility():
    r = pd.Series([0.01, -0.02, 0.015, -0.005])
    expected = r.std(ddof=1) * np.sqrt(12)
    assert annualized_volatility(r, periods_per_year=12) == pytest.approx(expected)


def test_sharpe_uses_excess_returns():
    r = pd.Series([0.02, 0.01, 0.03, -0.01, 0.02])
    rf = 0.12
    ppy = 12
    rf_period = (1 + rf) ** (1 / ppy) - 1
    excess = r - rf_period
    expected = excess.mean() / excess.std(ddof=1) * np.sqrt(ppy)
    assert sharpe_ratio(r, periods_per_year=ppy, risk_free=rf) == pytest.approx(expected)
    assert sharpe_ratio(pd.Series([0.01, 0.01, 0.01])) == 0.0


def test_sortino_downside_deviation():
    r = pd.Series([0.02, -0.01, 0.03, -0.04])
    downside = np.minimum(r.to_numpy(), 0.0)
    downside_dev = np.sqrt(np.mean(downside**2))
    expected = r.mean() / downside_dev * np.sqrt(12)
    assert sortino_ratio(r, periods_per_year=12) == pytest.approx(expected)
    assert sortino_ratio(pd.Series([0.01, 0.02])) == 0.0


def test_t_statistic():
    r = pd.Series([0.01, 0.02, -0.01, 0.03])
    expected = r.mean() / r.std(ddof=1) * np.sqrt(len(r))
    assert t_statistic(r) == pytest.approx(expected)
    assert t_statistic(pd.Series([], dtype=float)) == 0.0


def test_alpha_beta_perfect_comovement():
    bench = pd.Series([0.01, -0.02, 0.015, 0.005, -0.01, 0.02])
    strategy = 2.0 * bench
    res = alpha_beta(strategy, bench, periods_per_year=12, risk_free=0.0)
    assert res["beta"] == pytest.approx(2.0)
    assert res["alpha"] == pytest.approx(0.0, abs=1e-12)
    assert res["r_squared"] == pytest.approx(1.0)
