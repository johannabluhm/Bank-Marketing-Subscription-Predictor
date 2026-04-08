"""Pydantic v2 schemas for Bank Marketing API inputs.

All models use ConfigDict(extra="forbid") so unknown fields will be rejected
with a 422 when used in FastAPI endpoints.
"""

from typing import List, Optional, Literal, Annotated

from pydantic import BaseModel, ConfigDict, Field


class BankMarketingRecord(BaseModel):
    """Single record input schema for bank marketing features.

    Validates types, ranges and allowed categorical values before any business logic.
    Unknown fields are forbidden (extra="forbid").
    """

    model_config = ConfigDict(extra="forbid")

    age: Annotated[int, Field(ge=18, le=120)] = Field(
        ..., description="Age in years (18-120)"
    )

    job: Literal[
        "admin.",
        "unknown",
        "unemployed",
        "management",
        "housemaid",
        "entrepreneur",
        "student",
        "blue-collar",
        "self-employed",
        "retired",
        "technician",
        "services",
    ] = Field(..., description="Type of job (categorical)")

    marital: Literal["married", "single", "divorced"] = Field(...)

    education: Literal["unknown", "secondary", "primary", "tertiary"] = Field(...)

    default: Literal["yes", "no"] = Field(..., description="Has credit in default?")

    balance: int = Field(..., description="Average yearly balance (can be negative)")

    housing: Literal["yes", "no"] = Field(..., description="Has housing loan?")

    loan: Literal["yes", "no"] = Field(..., description="Has personal loan?")

    contact: Literal["telephone", "cellular", "unknown"] = Field(...)

    day: Annotated[int, Field(ge=1, le=31)] = Field(
        ..., description="Last contact day of the month (1-31)"
    )

    month: Literal[
        "jan",
        "feb",
        "mar",
        "apr",
        "may",
        "jun",
        "jul",
        "aug",
        "sep",
        "oct",
        "nov",
        "dec",
    ] = Field(..., description="Last contact month (three-letter lowercase)")

    duration: Annotated[int, Field(ge=0)] = Field(
        ..., description="Last contact duration, in seconds (>=0)"
    )

    campaign: Annotated[int, Field(ge=0)] = Field(
        ...,
        description="Number of contacts performed during this campaign for this client",
    )

    pdays: Annotated[int, Field(ge=-1)] = Field(
        ...,
        description="Days passed after last contact (-1 means not previously contacted)",
    )

    previous: Annotated[int, Field(ge=0)] = Field(
        ..., description="Number of contacts performed before this campaign"
    )

    poutcome: Literal["unknown", "other", "failure", "success"] = Field(
        ..., description="Outcome of the previous marketing campaign"
    )


class PredictionRequest(BaseModel):
    """Request model for predictions. Accepts a list of records.

    Unknown top-level fields are forbidden. The `records` list must contain at
    least one validated `BankMarketingRecord`.
    """

    model_config = ConfigDict(extra="forbid")

    records: Annotated[List[BankMarketingRecord], Field(min_length=1)]


class PredictionResponse(BaseModel):
    """Standardized prediction response.

    Contains predicted class labels and optional probabilities and metadata.
    """

    model_config = ConfigDict(extra="forbid")

    predictions: List[int]
    probabilities: Optional[List[float]] = None
    metadata: Optional[dict] = None
