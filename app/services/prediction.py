from app import messages
from app.model_store import ModelUnavailableError
from app.schemas import ExtractResponse, PredictRequest, PredictResponse, Tag
from app.services.tagging import SYMPTOMS, extract


class PredictionError(Exception):
    code: str
    message: str
    hint: str = ""
    status: int


class NoSymptomsError(PredictionError):
    code, message, status = "no_symptoms", messages.NO_SYMPTOMS, 422


class UnrecognisedError(PredictionError):
    code, message, hint, status = "unrecognised", messages.UNAVAILABLE, messages.UNRECOGNISED_HINT, 422


class UnavailableError(PredictionError):
    code, message, hint, status = "unavailable", messages.UNAVAILABLE, messages.RETRY_HINT, 503


def _tags(tags: list[str]) -> list[Tag]:
    return [Tag(tag=t, label=SYMPTOMS[t]) for t in tags]


def read_description(text: str, selected: list[str]) -> ExtractResponse:
    """Match free text to symptoms, for the patient to confirm."""
    if not text.strip() and not selected:
        raise NoSymptomsError
    detected, negated = extract(text)
    if not detected and not any(s in SYMPTOMS for s in selected):
        raise UnrecognisedError
    return ExtractResponse(detected=_tags(detected), negated=_tags(negated))


def predict(request: PredictRequest, predictor) -> PredictResponse:
    if not request.symptoms:
        raise NoSymptomsError
    symptoms = {s for s in request.symptoms if s in SYMPTOMS}
    if not symptoms:
        raise UnrecognisedError
    try:
        conditions = predictor.predict(symptoms)
    except ModelUnavailableError as exc:
        raise UnavailableError from exc
    if not conditions:
        raise UnavailableError
    return PredictResponse(
        conditions=conditions,
        model_version=predictor.version,
        disclaimer=messages.DISCLAIMER,
    )
