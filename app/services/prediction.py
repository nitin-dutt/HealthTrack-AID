from app import messages
from app.model_store import ModelUnavailableError
from app.schemas import ExtractResponse, PredictRequest, PredictResponse, Tag
from app.services import monitoring
from app.services.safety import doctor_advice, is_crisis, urgent_reasons
from app.services.semantic import get_matcher
from app.services.tagging import SYMPTOMS, extract

# With fewer symptoms than this, results are marked as low confidence.
MIN_CONFIDENT_SYMPTOMS = 3


class PredictionError(Exception):
    code: str
    message: str
    hint: str = ""
    status: int

    def __init__(self, urgent: list[str] | None = None, crisis: bool = False):
        """Warnings travel with the error, so they show even when there is nothing to predict."""
        super().__init__()
        self.urgent, self.crisis = urgent or [], crisis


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
    urgent, crisis = urgent_reasons(set(selected), text=text), is_crisis(text)
    detected, negated = extract(text)
    matcher = get_matcher()
    guessed = matcher.suggest(text, exclude={*detected, *negated, *selected}) if matcher else []
    detected = detected + guessed
    if not detected and not any(s in SYMPTOMS for s in selected):
        monitoring.count("unrecognised")
        raise UnrecognisedError(urgent, crisis)
    return ExtractResponse(
        detected=_tags(detected), negated=_tags(negated), guessed=_tags(guessed), urgent=urgent, crisis=crisis
    )


def predict(request: PredictRequest, predictor, excluded: list[str] | None = None) -> PredictResponse:
    """`excluded` holds symptoms the patient denied, which are never suggested back."""
    if not request.symptoms:
        raise NoSymptomsError
    symptoms = {s for s in request.symptoms if s in SYMPTOMS}
    if not symptoms:
        monitoring.count("unrecognised")
        raise UnrecognisedError
    try:
        conditions = predictor.predict(symptoms)
    except ModelUnavailableError as exc:
        monitoring.count("unavailable")
        raise UnavailableError(urgent_reasons(symptoms, request.severity)) from exc
    if not conditions:
        monitoring.count("unavailable")
        raise UnavailableError(urgent_reasons(symptoms, request.severity))
    low = len(symptoms) < MIN_CONFIDENT_SYMPTOMS or conditions[0].confidence < predictor.low_confidence_threshold
    follow_ups = _tags(predictor.follow_ups(conditions, symptoms | set(excluded or []))) if low else []
    # Never offer the same symptom in both the follow-up question and a condition's list.
    known = symptoms | set(excluded or []) | {tag.tag for tag in follow_ups}
    for condition in conditions:
        condition.also_common = _tags(predictor.typical(condition.id, known))
    monitoring.count("predictions")
    if low:
        monitoring.count("low_confidence")
    return PredictResponse(
        conditions=conditions,
        urgent=urgent_reasons(symptoms, request.severity),
        advice=doctor_advice(symptoms, request.duration_days),
        low_confidence=low,
        follow_ups=follow_ups,
        model_version=predictor.version,
        disclaimer=messages.DISCLAIMER,
    )
