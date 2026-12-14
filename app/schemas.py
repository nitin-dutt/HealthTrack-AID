from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Severity = Literal["mild", "moderate", "severe"]


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    symptoms: list[str] = Field(default_factory=list, max_length=200)
    duration_days: int | None = Field(default=None, ge=0, le=365)
    severity: Severity | None = None


class FormInput(PredictRequest):
    """The web form: the description is shown on the summary, never used to predict."""

    description: str = Field(default="", max_length=1000)


class ExtractRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(default="", max_length=1000)


class Tag(BaseModel):
    tag: str
    label: str


class ExtractResponse(BaseModel):
    detected: list[Tag]
    negated: list[Tag]
    guessed: list[Tag] = Field(default_factory=list)  # also listed in `detected`
    urgent: list[str] = Field(default_factory=list)
    crisis: bool = False


class ConditionScore(BaseModel):
    id: str
    label: str
    confidence: float = Field(ge=0, le=1)
    matched_symptoms: list[str]
    also_common: list[Tag] = Field(default_factory=list)  # typical of it, and not mentioned


class PredictResponse(BaseModel):
    conditions: list[ConditionScore]
    urgent: list[str] = Field(default_factory=list)
    crisis: bool = False
    advice: list[str] = Field(default_factory=list)
    low_confidence: bool = False
    follow_ups: list[Tag] = Field(default_factory=list)
    model_version: str
    disclaimer: str


class ErrorResponse(BaseModel):
    code: Literal["no_symptoms", "unrecognised", "unavailable", "invalid_input"]
    message: str
    hint: str = ""
    urgent: list[str] = Field(default_factory=list)
    crisis: bool = False


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    model_loaded: bool
    model_version: str
    text_matching: bool


class Metrics(BaseModel):
    requests: int
    errors: int
    predictions: int
    low_confidence: int
    unrecognised: int
    unavailable: int
