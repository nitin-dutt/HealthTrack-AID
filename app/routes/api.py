from fastapi import APIRouter, Depends

from app.model_store import get_predictor
from app.schemas import (
    ErrorResponse,
    ExtractRequest,
    ExtractResponse,
    PredictRequest,
    PredictResponse,
)
from app.services import prediction

router = APIRouter(prefix="/api/v1")


@router.post(
    "/predict",
    response_model=PredictResponse,
    responses={422: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
def predict(body: PredictRequest, predictor=Depends(get_predictor)):
    return prediction.predict(body, predictor)


@router.post("/extract", response_model=ExtractResponse, responses={422: {"model": ErrorResponse}})
def extract(body: ExtractRequest):
    return prediction.read_description(body.text, [])
