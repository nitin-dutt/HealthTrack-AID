from app import messages
from app.model_store import SYMPTOMS, ModelUnavailableError
from app.schemas import PredictRequest, PredictResponse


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


def _match_text(text: str) -> set[str]:
    # Placeholder: label match only. Aliases and negation arrive with the tag matcher.
    lowered = text.lower()
    return {tag for tag, label in SYMPTOMS.items() if label.lower() in lowered}


def predict(request: PredictRequest, predictor) -> PredictResponse:
    description = request.description.strip()
    if not request.symptoms and not description:
        raise NoSymptomsError
    symptoms = {s for s in request.symptoms if s in SYMPTOMS} | _match_text(description)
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
