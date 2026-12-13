import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.model_store import UnavailablePredictor, get_predictor
from app.services import monitoring


@pytest.fixture
def client():
    monitoring.reset()
    return TestClient(create_app())


def test_health_reports_the_loaded_model(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok" and response.json()["model_loaded"] is True


def test_health_is_degraded_without_a_model(client):
    client.app.dependency_overrides[get_predictor] = UnavailablePredictor
    response = client.get("/health")
    assert response.status_code == 503 and response.json()["status"] == "degraded"


def test_metrics_count_outcomes(client):
    client.post("/api/v1/predict", json={"symptoms": ["fever"]})
    client.post("/api/v1/extract", json={"text": "zzzz qqqq"})
    client.app.dependency_overrides[get_predictor] = UnavailablePredictor
    client.post("/api/v1/predict", json={"symptoms": ["fever"]})
    counts = client.get("/metrics").json()
    assert counts == {"requests": 3, "errors": 1, "predictions": 1, "low_confidence": 1,
                      "unrecognised": 1, "unavailable": 1}


def test_metrics_hold_no_patient_text(client):
    client.post("/predict", data={"symptoms": ["chest_pain"], "description": "secret words here"})
    assert "secret" not in client.get("/metrics").text
    assert all(isinstance(value, int) for value in client.get("/metrics").json().values())
