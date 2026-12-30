"""quant-core: quantitative library for signals, evaluation, backtesting, risk, and portfolio construction."""

from quant_core.backtest import run_backtest
from quant_core.evaluation import (
    forward_returns,
    ic_summary,
    information_coefficient,
    quintile_returns,
    quintile_summary,
)
from quant_core.portfolio import (
    equal_weight_weights,
    quantile_weights,
    rank_weights,
)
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
from quant_core.signals import (
    momentum_signal,
    residual_momentum_signal,
    to_monthly_prices,
)
from quant_core.universe import membership_panel

__all__ = [
    "alpha_beta",
    "annualized_volatility",
    "cagr",
    "cvar_historical",
    "equal_weight_weights",
    "forward_returns",
    "ic_summary",
    "information_coefficient",
    "max_drawdown",
    "membership_panel",
    "momentum_signal",
    "quantile_weights",
    "quintile_returns",
    "quintile_summary",
    "rank_weights",
    "residual_momentum_signal",
    "run_backtest",
    "sharpe_ratio",
    "sortino_ratio",
    "t_statistic",
    "to_monthly_prices",
    "var_historical",
]

__version__ = "0.2.0"
