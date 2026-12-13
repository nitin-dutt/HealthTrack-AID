"""Operational endpoints: is the service able to predict, and how is it being used."""

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.model_store import UnavailablePredictor, get_predictor
from app.schemas import Health, Metrics
from app.services import monitoring
from app.services.semantic import get_matcher

router = APIRouter()


@router.get("/health", response_model=Health, responses={503: {"model": Health}})
def health(predictor=Depends(get_predictor)):
    loaded = not isinstance(predictor, UnavailablePredictor)
    body = Health(
        status="ok" if loaded else "degraded",
        model_loaded=loaded,
        model_version=predictor.version,
        text_matching=get_matcher() is not None,
    )
    return JSONResponse(body.model_dump(), status_code=200 if loaded else 503)


@router.get("/metrics", response_model=Metrics)
def metrics():
    return monitoring.snapshot()
