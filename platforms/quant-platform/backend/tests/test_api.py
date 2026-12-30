import numpy as np
import pandas as pd
import pytest
from app.main import app
from app.services import market_data
from fastapi.testclient import TestClient

client = TestClient(app)


def test_root_and_health():
    root = client.get("/")
    assert root.status_code == 200
    assert root.json()["status"] == "running"
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"


def test_risk_metrics():
    returns = [0.02, -0.01, 0.03, -0.04, 0.01, 0.0]
    res = client.post(
        "/api/v1/risk/metrics",
        json={"returns": returns, "periods_per_year": 12, "confidence": 0.95},
    )
    assert res.status_code == 200
    body = res.json()
    for key in [
        "var_historical",
        "cvar_historical",
        "annualized_volatility",
        "sharpe",
        "sortino",
        "max_drawdown",
        "t_stat",
        "n_periods",
    ]:
        assert key in body
    assert body["n_periods"] == 6
    assert body["max_drawdown"] <= 0.0


def test_price_backtest_run():
    payload = {
        "dates": ["2020-01-31", "2020-02-29", "2020-03-31"],
        "prices": {"A": [100.0, 110.0, 121.0], "B": [100.0, 100.0, 90.0]},
        "weights": {"A": [1.0, 0.0, 0.0], "B": [0.0, 1.0, 0.0]},
        "initial_capital": 100.0,
        "transaction_cost_bps": 0.0,
        "periods_per_year": 12,
    }
    res = client.post("/api/v1/backtest/run", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body["equity_curve"][-1]["value"] == pytest.approx(99.0)
    assert body["metrics"]["total_return"] == pytest.approx(-0.01)
    assert len(body["returns"]) == 3


def test_price_backtest_mismatched_lengths_returns_422():
    payload = {
        "dates": ["2020-01-31", "2020-02-29", "2020-03-31"],
        "prices": {"A": [100.0, 110.0]},
        "weights": {"A": [1.0, 1.0, 1.0]},
    }
    res = client.post("/api/v1/backtest/run", json=payload)
    assert res.status_code == 422


def test_portfolio_weights():
    res = client.post(
        "/api/v1/portfolio/weights",
        json={
            "signal": {"A": 5.0, "B": 4.0, "C": 3.0, "D": 2.0, "E": 1.0},
            "n_long": 2,
        },
    )
    assert res.status_code == 200
    weights = res.json()["weights"]
    assert weights["A"] == pytest.approx(0.5)
    assert weights["B"] == pytest.approx(0.5)
    assert weights["E"] == pytest.approx(0.0)


def test_momentum_backtest_with_mocked_prices(monkeypatch):
    dates = pd.bdate_range("2018-01-01", periods=900)
    t = np.arange(len(dates))
    prices = pd.DataFrame(
        {
            "A": 100.0 * np.exp(0.0008 * t),
            "B": 100.0 * np.exp(0.0001 * t),
            "C": 100.0 * np.exp(-0.0002 * t),
        },
        index=dates,
    )
    monkeypatch.setattr(market_data, "fetch_prices", lambda *args, **kwargs: prices)

    res = client.post(
        "/api/v1/backtest/momentum",
        json={
            "tickers": ["A", "B", "C"],
            "start": "2018-01-01",
            "lookback_months": 12,
            "skip_months": 1,
            "long_quantile": 0.34,
            "transaction_cost_bps": 10.0,
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert len(body["equity_curve"]) > 12
    assert np.isfinite(body["metrics"]["sharpe"])
    assert body["metrics"]["max_drawdown"] <= 0.0
