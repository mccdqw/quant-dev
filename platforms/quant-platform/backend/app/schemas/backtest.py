
from pydantic import BaseModel, Field


class PriceBacktestRequest(BaseModel):
    dates: list[str] = Field(min_length=2)
    prices: dict[str, list[float]]
    weights: dict[str, list[float]]
    initial_capital: float = Field(default=1_000_000.0, gt=0)
    transaction_cost_bps: float = Field(default=0.0, ge=0)
    periods_per_year: int = Field(default=252, gt=0)
    risk_free: float = 0.0
    gross_leverage: float = Field(default=1.0, gt=0)


class MomentumBacktestRequest(BaseModel):
    tickers: list[str] = Field(min_length=2)
    start: str = "2018-01-01"
    end: str | None = None
    lookback_months: int = Field(default=12, ge=2)
    skip_months: int = Field(default=1, ge=0)
    vol_adjusted: bool = False
    long_quantile: float = Field(default=0.2, gt=0, le=1)
    short_quantile: float = Field(default=0.0, ge=0, le=1)
    transaction_cost_bps: float = Field(default=10.0, ge=0)
    initial_capital: float = Field(default=1_000_000.0, gt=0)
    risk_free: float = 0.0
