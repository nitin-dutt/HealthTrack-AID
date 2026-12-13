from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from pydantic import ValidationError

from app import messages
from app.model_store import UnavailablePredictor, get_predictor
from app.schemas import FormInput
from app.services import prediction
from app.services.safety import is_crisis, urgent_reasons
from app.services.tagging import extract
from app.templating import templates

router = APIRouter()

INVALID_INPUT = (
    "Please check the duration (0 to 365 days) and keep the description under 1000 characters."
)


def posted_form(
    symptoms: list[str] = Form(default=[]),
    description: str = Form(default=""),
    duration_days: str = Form(default=""),
    severity: str = Form(default=""),
) -> dict:
    return {
        "symptoms": symptoms,
        # Browsers send line breaks as two characters but count them as one.
        "description": description.replace("\r\n", "\n"),
        "duration_days": duration_days or None,
        "severity": severity or None,
    }


def _form_page(request: Request, status_code: int = 200, **context):
    context.setdefault("form", FormInput())
    return templates.TemplateResponse(request, "index.html", context, status_code=status_code)


def _validate(request: Request, raw: dict):
    try:
        return FormInput(**raw), None
    except ValidationError:
        kept = FormInput(symptoms=raw["symptoms"][:200])
        return None, _form_page(request, 422, form=kept, error=INVALID_INPUT)


def _error_page(request: Request, form: FormInput, exc: prediction.PredictionError, urgent, crisis):
    # Under the crisis message, "try words like fever" reads as brushing the patient off.
    hidden = crisis and isinstance(exc, prediction.UnrecognisedError)
    return _form_page(
        request, exc.status, form=form, urgent=urgent, crisis=crisis,
        error=None if hidden else exc.message, hint=None if hidden else exc.hint,
    )


def _results(request: Request, form: FormInput, predictor):
    try:
        described, denied = extract(form.description)
        # Warnings also cover the patient's own words, and still show if the model fails.
        urgent = urgent_reasons({*form.symptoms, *described}, form.severity, form.description)
        crisis = is_crisis(form.description)
        result = prediction.predict(form, predictor, excluded=denied)
    except prediction.PredictionError as exc:
        return _error_page(request, form, exc, urgent, crisis)
    context = {"form": form, "result": result, "low_confidence_message": messages.LOW_CONFIDENCE, "urgent": urgent, "crisis": crisis}
    return templates.TemplateResponse(request, "results.html", context)


@router.get("/", response_class=HTMLResponse)
def form_page(request: Request, predictor=Depends(get_predictor)):
    # Say so before the patient fills anything in, not after.
    return _form_page(request, model_down=isinstance(predictor, UnavailablePredictor))


@router.post("/extract", response_class=HTMLResponse)
def confirm_page(request: Request, raw: dict = Depends(posted_form), predictor=Depends(get_predictor)):
    """The main form posts here. Without a description there is nothing to confirm."""
    form, invalid = _validate(request, raw)
    if invalid:
        return invalid
    if not form.description.strip():
        return _results(request, form, predictor)
    try:
        found = prediction.read_description(form.description, form.symptoms)
    except prediction.PredictionError as exc:
        return _error_page(request, form, exc, exc.urgent, exc.crisis)
    merged = dict.fromkeys([*form.symptoms, *(t.tag for t in found.detected)])
    return _form_page(
        request,
        form=form.model_copy(update={"symptoms": list(merged)}),
        confirming=True,
        found=found,
        model_down=isinstance(predictor, UnavailablePredictor),
        urgent=found.urgent,
        crisis=found.crisis,
    )


@router.post("/predict", response_class=HTMLResponse)
def results_page(request: Request, raw: dict = Depends(posted_form), predictor=Depends(get_predictor)):
    form, invalid = _validate(request, raw)
    return invalid or _results(request, form, predictor)
