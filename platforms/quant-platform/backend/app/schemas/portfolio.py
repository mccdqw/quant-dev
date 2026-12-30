from pydantic import BaseModel, Field


class WeightsRequest(BaseModel):
    signal: dict[str, float] = Field(min_length=1)
    n_long: int = Field(gt=0)
    n_short: int = Field(default=0, ge=0)
    gross_leverage: float = Field(default=1.0, gt=0)


class WeightsResponse(BaseModel):
    weights: dict[str, float]
