from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.model_store import get_predictor
from app.routes import api, pages
from app.schemas import ErrorResponse
from app.services.prediction import PredictionError
from app.services.semantic import get_matcher


def create_app() -> FastAPI:
    app = FastAPI(title="HealthTrack Symptom Checker")
    get_predictor()  # load once at startup, not on the first request
    get_matcher()
    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
    app.include_router(pages.router)
    app.include_router(api.router)

    @app.exception_handler(PredictionError)
    def prediction_error(_: Request, exc: PredictionError) -> JSONResponse:
        body = ErrorResponse(code=exc.code, message=exc.message, hint=exc.hint)
        return JSONResponse(body.model_dump(), status_code=exc.status)

    return app


app = create_app()
