import numpy as np
import pandas as pd
import pytest
from quant_core.portfolio import equal_weight_weights, quantile_weights, rank_weights


def _signal():
    idx = pd.date_range("2020-01-31", periods=2, freq="ME")
    cols = ["A", "B", "C", "D", "E"]
    data = [[5.0, 4.0, 3.0, 2.0, 1.0], [1.0, 5.0, 2.0, 4.0, 3.0]]
    return pd.DataFrame(data, index=idx, columns=cols)


def test_rank_weights_long_only():
    w = rank_weights(_signal(), n_long=2)
    row = w.iloc[0]
    assert row["A"] == pytest.approx(0.5)
    assert row["B"] == pytest.approx(0.5)
    assert row[["C", "D", "E"]].sum() == 0.0
    assert w.abs().sum(axis=1).iloc[0] == pytest.approx(1.0)


def test_rank_weights_long_short():
    w = rank_weights(_signal(), n_long=1, n_short=1)
    row = w.iloc[0]
    assert row["A"] == pytest.approx(0.5)
    assert row["E"] == pytest.approx(-0.5)
    assert w.sum(axis=1).iloc[0] == pytest.approx(0.0)
    assert w.abs().sum(axis=1).iloc[0] == pytest.approx(1.0)


def test_rank_weights_insufficient_names_and_quantiles():
    s = pd.DataFrame([[1.0, 2.0, np.nan, 4.0]], columns=["A", "B", "C", "D"])
    w = rank_weights(s, n_long=3, n_short=2)
    assert w.abs().sum().sum() == 0.0  # only 3 valid names, need 5

    wq = quantile_weights(s, long_quantile=0.34)
    assert wq.loc[:, "D"].iloc[0] == pytest.approx(0.5)
    assert wq.loc[:, "B"].iloc[0] == pytest.approx(0.5)
    assert wq.loc[:, "A"].iloc[0] == 0.0


def test_quantile_weights_long_short():
    idx = pd.date_range("2020-01-31", periods=1, freq="ME")
    cols = [f"S{i}" for i in range(1, 11)]
    s = pd.DataFrame([list(range(1, 11))], index=idx, columns=cols, dtype=float)
    w = quantile_weights(s, long_quantile=0.2, short_quantile=0.2)
    row = w.iloc[0]
    assert row["S10"] == pytest.approx(0.25)
    assert row["S9"] == pytest.approx(0.25)
    assert row["S1"] == pytest.approx(-0.25)
    assert row["S2"] == pytest.approx(-0.25)
    assert row.abs().sum() == pytest.approx(1.0)
    assert row.sum() == pytest.approx(0.0)


def test_equal_weight_weights():
    s = pd.DataFrame([[1.0, np.nan, 3.0, 4.0]], columns=["A", "B", "C", "D"])
    w = equal_weight_weights(s)
    assert w.iloc[0]["A"] == pytest.approx(1 / 3)
    assert w.iloc[0]["B"] == 0.0
    assert w.abs().sum(axis=1).iloc[0] == pytest.approx(1.0)
