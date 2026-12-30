import numpy as np
import pandas as pd
import pytest
from quant_core.backtest import run_backtest

DATES = pd.to_datetime(["2020-01-31", "2020-02-29", "2020-03-31"])


def test_weights_apply_to_next_period_no_lookahead():
    prices = pd.DataFrame(
        {"A": [100.0, 110.0, 121.0], "B": [100.0, 100.0, 90.0]}, index=DATES
    )
    weights = pd.DataFrame(
        {"A": [1.0, 0.0, 0.0], "B": [0.0, 1.0, 0.0]}, index=DATES
    )
    res = run_backtest(
        prices, weights, initial_capital=100.0, transaction_cost_bps=0.0, periods_per_year=12
    )
    # Period 1 return uses weights decided at DATES[0] (A) -> +10%
    assert res["returns"].iloc[1] == pytest.approx(0.10)
    # Period 2 return uses weights decided at DATES[1] (B) -> -10%
    assert res["returns"].iloc[2] == pytest.approx(-0.10)
    assert res["equity_curve"].iloc[-1] == pytest.approx(100.0 * 1.10 * 0.90)


def test_normalizes_gross_leverage():
    prices = pd.DataFrame(
        {"A": [100.0, 110.0], "B": [100.0, 120.0]}, index=DATES[:2]
    )
    # Raw weights sum to 2 gross -> rescaled to 0.5 / 0.5 at gross 1
    weights = pd.DataFrame({"A": [1.0, 1.0], "B": [1.0, 1.0]}, index=DATES[:2])
    res = run_backtest(prices, weights, periods_per_year=12)
    assert res["gross_returns"].iloc[1] == pytest.approx(0.15)


def test_transaction_costs_and_turnover():
    prices = pd.DataFrame({"A": [100.0, 110.0, 121.0]}, index=DATES)
    weights = pd.DataFrame({"A": [1.0, 1.0, 1.0]}, index=DATES)
    # 100 bps = 1% cost per dollar traded. Period 1: enter from cash (turnover 1),
    # period 2: no trade (turnover 0).
    res = run_backtest(
        prices, weights, transaction_cost_bps=100.0, periods_per_year=12
    )
    assert res["turnover"].iloc[1] == pytest.approx(1.0)
    assert res["turnover"].iloc[2] == pytest.approx(0.0)
    assert res["returns"].iloc[1] == pytest.approx(0.10 - 0.01)
    assert res["returns"].iloc[2] == pytest.approx(0.10)
    assert res["avg_turnover"] == pytest.approx(1.0 / 3.0)


def test_metrics_present_and_finite():
    rng = np.random.default_rng(0)
    idx = pd.date_range("2018-01-31", periods=60, freq="ME")
    prices = pd.DataFrame(
        100 * np.cumprod(1 + rng.normal(0, 0.03, size=(60, 4)), axis=0),
        index=idx,
        columns=list("ABCD"),
    )
    signal = pd.DataFrame(rng.normal(size=(60, 4)), index=idx, columns=list("ABCD"))
    from quant_core.portfolio import rank_weights

    weights = rank_weights(signal, n_long=2)
    res = run_backtest(
        prices, weights, transaction_cost_bps=10.0, periods_per_year=12, risk_free=0.02
    )
    for key in [
        "total_return",
        "cagr",
        "annualized_volatility",
        "sharpe",
        "sortino",
        "max_drawdown",
        "t_stat",
        "avg_turnover",
    ]:
        assert np.isfinite(res[key]), key
    assert res["max_drawdown"] <= 0.0


def test_validation_errors():
    prices = pd.DataFrame({"A": [100.0, 110.0]}, index=DATES[:2])
    weights = pd.DataFrame({"B": [1.0, 1.0]}, index=DATES[:2])
    with pytest.raises(ValueError):
        run_backtest(prices, weights)
    with pytest.raises(ValueError):
        run_backtest(prices, prices, gross_leverage=0)
    with pytest.raises(ValueError):
        run_backtest(prices, prices, transaction_cost_bps=-1)
