import pandas as pd
from quant_core.universe import membership_panel


def test_membership_panel_point_in_time():
    history = pd.DataFrame(
        {
            "date": ["2020-01-01", "2020-02-15", "2020-03-01"],
            "tickers": ["A,B", "B,C", "A,C,D"],
        }
    )
    dates = pd.to_datetime(["2019-12-31", "2020-01-31", "2020-02-29", "2020-03-31"])
    panel = membership_panel(history, dates)

    assert list(panel.columns) == ["A", "B", "C", "D"]
    # Before first effective date: no members
    assert not panel.loc["2019-12-31"].any()
    # Jan: A, B
    assert panel.loc["2020-01-31", "A"] and panel.loc["2020-01-31", "B"]
    assert not panel.loc["2020-01-31", "C"]
    # Feb 29: last effective <= date is Feb 15 -> B, C (A dropped)
    assert panel.loc["2020-02-29", "B"] and panel.loc["2020-02-29", "C"]
    assert not panel.loc["2020-02-29", "A"]
    # Mar 31: A, C, D
    assert set(panel.loc["2020-03-31"][panel.loc["2020-03-31"]].index) == {"A", "C", "D"}


def test_membership_panel_requires_columns():
    import pytest

    with pytest.raises(ValueError):
        membership_panel(pd.DataFrame({"foo": []}), pd.DatetimeIndex([]))
