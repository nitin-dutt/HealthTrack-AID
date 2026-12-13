from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app import messages
from app.model_store import get_predictor
from app.routes import api, ops, pages
from app.schemas import ErrorResponse
from app.services import monitoring
from app.services.prediction import PredictionError
from app.services.semantic import get_matcher


def create_app() -> FastAPI:
    app = FastAPI(title="HealthTrack Symptom Checker")
    get_predictor()  # load once at startup, not on the first request
    get_matcher()
    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "frontend" / "static"), name="static")
    app.include_router(pages.router)
    app.include_router(api.router)
    app.include_router(ops.router)

    @app.middleware("http")
    async def count_requests(request: Request, call_next):
        response = await call_next(request)
        if not request.url.path.startswith(("/static", "/health", "/metrics")):
            monitoring.count("requests")
            if response.status_code >= 500:
                monitoring.count("errors")
        return response

    @app.exception_handler(PredictionError)
    def prediction_error(_: Request, exc: PredictionError) -> JSONResponse:
        body = ErrorResponse(
            code=exc.code, message=exc.message, hint=exc.hint, urgent=exc.urgent, crisis=exc.crisis
        )
        return JSONResponse(body.model_dump(), status_code=exc.status)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        if not request.url.path.startswith("/api/"):
            return await request_validation_exception_handler(request, exc)
        error = exc.errors()[0]
        field = ".".join(str(part) for part in error["loc"] if part != "body")
        body = ErrorResponse(code="invalid_input", message=messages.INVALID_REQUEST, hint=f"{field}: {error['msg']}")
        return JSONResponse(body.model_dump(), status_code=422)

    return app


app = create_app()
