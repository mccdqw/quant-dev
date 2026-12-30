"""Service layer connecting FastAPI endpoints to quant-core."""

from __future__ import annotations

import pandas as pd
from quant_core import (
    annualized_volatility,
    cvar_historical,
    max_drawdown,
    momentum_signal,
    quantile_weights,
    rank_weights,
    run_backtest,
    sharpe_ratio,
    sortino_ratio,
    t_statistic,
    to_monthly_prices,
    var_historical,
)

from app.schemas.backtest import MomentumBacktestRequest, PriceBacktestRequest
from app.schemas.portfolio import WeightsRequest
from app.schemas.risk import RiskMetricsRequest
from app.services import market_data

_METRIC_KEYS = [
    "total_return",
    "cagr",
    "annualized_volatility",
    "sharpe",
    "sortino",
    "max_drawdown",
    "t_stat",
    "avg_turnover",
    "annualized_turnover",
]


def _to_frame(dates: list[str], mapping: dict[str, list[float]]) -> pd.DataFrame:
    index = pd.to_datetime(dates)
    if index.has_duplicates:
        raise ValueError("dates must not contain duplicates")
    try:
        return pd.DataFrame(mapping, index=index)
    except ValueError as exc:
        raise ValueError(f"Price/weight series do not match dates length: {exc}") from exc


def _records(series: pd.Series) -> list[dict]:
    return [
        {"date": idx.strftime("%Y-%m-%d"), "value": float(value)}
        for idx, value in series.items()
        if pd.notna(value)
    ]


def _backtest_response(result: dict) -> dict:
    return {
        "metrics": {key: float(result[key]) for key in _METRIC_KEYS},
        "equity_curve": _records(result["equity_curve"]),
        "returns": _records(result["returns"]),
        "turnover": _records(result["turnover"]),
    }


def run_price_backtest(payload: PriceBacktestRequest) -> dict:
    prices = _to_frame(payload.dates, payload.prices)
    weights = _to_frame(payload.dates, payload.weights)
    result = run_backtest(
        prices,
        weights,
        initial_capital=payload.initial_capital,
        transaction_cost_bps=payload.transaction_cost_bps,
        periods_per_year=payload.periods_per_year,
        risk_free=payload.risk_free,
        gross_leverage=payload.gross_leverage,
    )
    return _backtest_response(result)


def run_momentum_backtest(payload: MomentumBacktestRequest) -> dict:
    prices = market_data.fetch_prices(payload.tickers, payload.start, payload.end)
    monthly = to_monthly_prices(prices)
    signal = momentum_signal(
        monthly,
        lookback_months=payload.lookback_months,
        skip_months=payload.skip_months,
        vol_adjusted=payload.vol_adjusted,
    )
    valid_dates = signal.dropna(how="all").index
    if len(valid_dates) < 2:
        raise ValueError(
            "Not enough history for the requested lookback. "
            "Provide a longer date range or shorter lookback_months."
        )

    monthly = monthly.loc[monthly.index >= valid_dates[0]]
    signal = signal.reindex(monthly.index)
    weights = quantile_weights(
        signal,
        long_quantile=payload.long_quantile,
        short_quantile=payload.short_quantile,
    )
    result = run_backtest(
        monthly,
        weights,
        initial_capital=payload.initial_capital,
        transaction_cost_bps=payload.transaction_cost_bps,
        periods_per_year=12,
        risk_free=payload.risk_free,
    )
    return _backtest_response(result)


def run_risk_metrics(payload: RiskMetricsRequest) -> dict:
    returns = pd.Series(payload.returns, dtype=float)
    equity = (1.0 + returns).cumprod()
    return {
        "var_historical": var_historical(returns, payload.confidence),
        "cvar_historical": cvar_historical(returns, payload.confidence),
        "annualized_volatility": annualized_volatility(
            returns, payload.periods_per_year
        ),
        "sharpe": sharpe_ratio(returns, payload.periods_per_year, payload.risk_free),
        "sortino": sortino_ratio(
            returns, payload.periods_per_year, payload.risk_free
        ),
        "max_drawdown": max_drawdown(equity),
        "t_stat": t_statistic(returns),
        "n_periods": len(returns),
    }


def run_portfolio_weights(payload: WeightsRequest) -> dict:
    signal = pd.DataFrame([payload.signal], index=[pd.Timestamp("2000-01-31")])
    weights = rank_weights(
        signal,
        n_long=payload.n_long,
        n_short=payload.n_short,
        gross_leverage=payload.gross_leverage,
    )
    return {"weights": {str(k): float(v) for k, v in weights.iloc[0].items()}}
