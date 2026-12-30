import numpy as np
import pandas as pd
import pytest
from quant_core.evaluation import (
    forward_returns,
    ic_summary,
    information_coefficient,
    quintile_returns,
    quintile_summary,
)


def test_forward_returns():
    prices = pd.DataFrame({"A": [100.0, 110.0, 99.0]})
    fwd = forward_returns(prices, horizon_months=1)
    assert fwd["A"].iloc[0] == pytest.approx(0.10)
    assert fwd["A"].iloc[1] == pytest.approx(-0.10)
    assert np.isnan(fwd["A"].iloc[2])


def test_information_coefficient_perfect_rank():
    idx = pd.date_range("2020-01-31", periods=2, freq="ME")
    signal = pd.DataFrame({"A": [1.0, 1.0], "B": [2.0, 2.0], "C": [3.0, 3.0]}, index=idx)
    fwd = pd.DataFrame({"A": [0.01, 0.01], "B": [0.02, 0.02], "C": [0.03, 0.03]}, index=idx)
    ic = information_coefficient(signal, fwd)
    assert len(ic) == 2
    assert np.allclose(ic.to_numpy(), 1.0)


def test_ic_summary():
    ic = pd.Series([0.1, 0.2, -0.1])
    summary = ic_summary(ic)
    expected_t = ic.mean() / ic.std(ddof=1) * np.sqrt(3)
    assert summary["mean_ic"] == pytest.approx(ic.mean())
    assert summary["ic_t_stat"] == pytest.approx(expected_t)
    assert summary["pct_positive"] == pytest.approx(2 / 3)
    assert summary["n_months"] == 3
    assert ic_summary(pd.Series([], dtype=float))["n_months"] == 0


def test_quintile_sort_staircase():
    idx = pd.date_range("2020-01-31", periods=1, freq="ME")
    cols = [f"S{i}" for i in range(1, 11)]
    signal = pd.DataFrame([list(range(1, 11))], index=idx, columns=cols, dtype=float)
    fwd = pd.DataFrame([[0.01 * i for i in range(1, 11)]], index=idx, columns=cols)
    qret = quintile_returns(signal, fwd, n_quantiles=5)
    # Q1 = mean(0.01, 0.02) = 0.015, Q5 = mean(0.09, 0.10) = 0.095
    assert qret["Q1"].iloc[0] == pytest.approx(0.015)
    assert qret["Q5"].iloc[0] == pytest.approx(0.095)
    summary = quintile_summary(qret)
    assert summary["spread_mean"] == pytest.approx(0.08)
    # monotonic staircase
    means = [summary["mean_returns"][f"Q{i}"] for i in range(1, 6)]
    assert means == sorted(means)


def test_quintile_sort_ignores_nan_signal():
    idx = pd.date_range("2020-01-31", periods=1, freq="ME")
    cols = [f"S{i}" for i in range(1, 11)]
    signal = pd.DataFrame([[np.nan] * 5 + list(range(1, 6))], index=idx, columns=cols, dtype=float)
    fwd = pd.DataFrame([[0.01 * i for i in range(1, 11)]], index=idx, columns=cols)
    qret = quintile_returns(signal, fwd, n_quantiles=5)
    # Only 5 valid names, one per bucket: Q1 gets S6 (0.06), Q5 gets S10 (0.10)
    assert qret["Q1"].iloc[0] == pytest.approx(0.06)
    assert qret["Q5"].iloc[0] == pytest.approx(0.10)
