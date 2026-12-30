from pydantic import BaseModel, Field


class RiskMetricsRequest(BaseModel):
    returns: list[float] = Field(min_length=2)
    periods_per_year: int = Field(default=252, gt=0)
    risk_free: float = 0.0
    confidence: float = Field(default=0.95, gt=0, lt=1)
