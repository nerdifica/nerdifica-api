from pydantic import BaseModel, ConfigDict, Field


class CompoundInterestRequest(BaseModel):
    # Upper bounds keep (1 + rate) ** periods inside float range and stop
    # absurd inputs from costing CPU; NaN/inf are rejected outright.
    model_config = ConfigDict(extra="forbid")

    principal: float = Field(gt=0, le=1e12, allow_inf_nan=False, description="Capital inicial")
    rate: float = Field(ge=0, le=1000, allow_inf_nan=False, description="Taxa de juros por período, em %")
    periods: int = Field(ge=0, le=1200, description="Número de períodos")


class CompoundInterestResponse(BaseModel):
    result: float
    interest_earned: float
