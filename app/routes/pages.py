from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from pydantic import ValidationError

from app.model_store import get_predictor
from app.schemas import PredictRequest
from app.services import prediction
from app.templating import templates

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def form_page(request: Request):
    return templates.TemplateResponse(request, "index.html", {"form": PredictRequest()})


@router.post("/predict", response_class=HTMLResponse)
def results_page(
    request: Request,
    symptoms: list[str] = Form(default=[]),
    description: str = Form(default=""),
    duration_days: str = Form(default=""),
    severity: str = Form(default=""),
    predictor=Depends(get_predictor),
):
    try:
        form = PredictRequest(
            symptoms=symptoms,
            description=description,
            duration_days=duration_days or None,
            severity=severity or None,
        )
    except ValidationError:
        context = {
            "form": PredictRequest(symptoms=symptoms[:100]),
            "error": "Please check the duration (0 to 365 days) and keep the description under 1000 characters.",
        }
        return templates.TemplateResponse(request, "index.html", context, status_code=422)
    try:
        result = prediction.predict(form, predictor)
    except prediction.PredictionError as exc:
        context = {"form": form, "error": exc.message, "hint": exc.hint}
        return templates.TemplateResponse(request, "index.html", context, status_code=exc.status)
    return templates.TemplateResponse(request, "results.html", {"form": form, "result": result})
