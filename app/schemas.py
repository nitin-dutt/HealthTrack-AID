from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["mild", "moderate", "severe"]


class PredictRequest(BaseModel):
    symptoms: list[str] = Field(default_factory=list, max_length=100)
    description: str = Field(default="", max_length=1000)
    duration_days: int | None = Field(default=None, ge=0, le=365)
    severity: Severity | None = None


class ConditionScore(BaseModel):
    id: str
    label: str
    confidence: float = Field(ge=0, le=1)
    matched_symptoms: list[str]


class PredictResponse(BaseModel):
    conditions: list[ConditionScore]
    model_version: str
    disclaimer: str


class ErrorResponse(BaseModel):
    code: Literal["no_symptoms", "unrecognised", "unavailable"]
    message: str
    hint: str = ""
