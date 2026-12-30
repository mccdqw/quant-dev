"""quant-core: quantitative library for backtesting, risk, and portfolio construction."""

from quant_core.backtest import run_backtest
from quant_core.risk import var_historical, cvar_historical, max_drawdown, sharpe_ratio, sortino_ratio

__all__ = [
    "run_backtest",
    "var_historical",
    "cvar_historical",
    "max_drawdown",
    "sharpe_ratio",
    "sortino_ratio",
]

__version__ = "0.1.0"