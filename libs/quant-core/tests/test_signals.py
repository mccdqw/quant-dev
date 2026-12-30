import numpy as np
import pandas as pd
import pytest
from quant_core.signals import (
    momentum_signal,
    residual_momentum_signal,
    to_monthly_prices,
)


def _monthly_prices(n_months=24):
    idx = pd.date_range("2020-01-31", periods=n_months, freq="ME")
    t = np.arange(n_months)
    return pd.DataFrame(
        {
            "A": 100.0 * 1.01 ** t,
            "B": 100.0 * 1.00 ** t,
        },
        index=idx,
    )


def test_to_monthly_prices_uses_month_end():
    idx = pd.date_range("2020-01-01", periods=40, freq="D")
    daily = pd.DataFrame({"A": range(100, 140)}, index=idx)
    monthly = to_monthly_prices(daily)
    assert list(monthly.index) == [pd.Timestamp("2020-01-31"), pd.Timestamp("2020-02-29")]
    assert monthly.loc["2020-01-31", "A"] == 130
    assert monthly.loc["2020-02-29", "A"] == 139


def test_momentum_12_1_formula():
    prices = _monthly_prices(24)
    sig = momentum_signal(prices, lookback_months=12, skip_months=1)
    # First valid month is position 12: P[11] / P[0] - 1
    assert sig.iloc[:12].isna().all().all()
    expected_a = (100.0 * 1.01**11) / 100.0 - 1.0
    assert sig["A"].iloc[12] == pytest.approx(expected_a)
    assert sig["B"].iloc[12] == pytest.approx(0.0)


@pytest.mark.parametrize("vol_adjusted", [False, True])
def test_momentum_has_no_lookahead(vol_adjusted):
    prices = _monthly_prices(30)
    sig = momentum_signal(prices, lookback_months=12, skip_months=1, vol_adjusted=vol_adjusted)
    cutoff = prices.index[24]
    tampered = prices.copy()
    tampered.loc[tampered.index > cutoff] = 999999.0
    sig_tampered = momentum_signal(
        tampered, lookback_months=12, skip_months=1, vol_adjusted=vol_adjusted
    )
    pd.testing.assert_series_equal(sig.loc[cutoff], sig_tampered.loc[cutoff])


def test_momentum_invalid_params():
    prices = _monthly_prices(12)
    with pytest.raises(ValueError):
        momentum_signal(prices, lookback_months=12, skip_months=12)
    with pytest.raises(ValueError):
        momentum_signal(prices, skip_months=-1)


def test_residual_momentum_has_no_lookahead():
    n = 80
    idx = pd.date_range("2018-01-31", periods=n, freq="ME")
    mkt_ret = [0.01 if i % 2 == 0 else -0.005 for i in range(n)]
    a_ret = [0.02 if i % 2 == 0 else -0.004 for i in range(n)]
    prices = pd.DataFrame(
        {
            "A": 100 * pd.Series(1 + pd.Series(a_ret)).cumprod().values,
            "MKT": 100 * pd.Series(1 + pd.Series(mkt_ret)).cumprod().values,
        },
        index=idx,
    )
    market = prices[["MKT"]]
    sig = residual_momentum_signal(
        prices[["A"]], market, lookback_months=12, skip_months=1, regression_window=36
    )
    cutoff = idx[-5]
    tampered = prices.copy()
    tampered.loc[tampered.index > cutoff, "A"] = 999999.0
    sig_tampered = residual_momentum_signal(
        tampered[["A"]], market, lookback_months=12, skip_months=1, regression_window=36
    )
    assert sig.loc[cutoff, "A"] == pytest.approx(sig_tampered.loc[cutoff, "A"], nan_ok=True)
