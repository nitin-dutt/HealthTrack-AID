import pytest
from fastapi.testclient import TestClient

from app import messages
from app.main import create_app
from app.model_store import ModelUnavailableError, get_predictor


class BrokenPredictor:
    version = "broken"

    def predict(self, symptoms, top_k=3):
        raise ModelUnavailableError


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
def client(app):
    return TestClient(app)


def _text(response):
    return response.text.replace("&#39;", "'")


def test_form_page_loads(client):
    assert client.get("/").status_code == 200


def test_empty_submission_shows_required_message(client):
    response = client.post("/predict", data={})
    assert response.status_code == 422
    assert messages.NO_SYMPTOMS in response.text


def test_unrecognised_text_shows_required_message(client):
    response = client.post("/predict", data={"description": "zzzz qqqq"})
    assert response.status_code == 422
    assert messages.UNAVAILABLE in response.text
    assert messages.UNRECOGNISED_HINT in _text(response)


def test_model_failure_shows_required_message(app, client):
    app.dependency_overrides[get_predictor] = BrokenPredictor
    response = client.post("/predict", data={"symptoms": "fever"})
    assert response.status_code == 503
    assert messages.UNAVAILABLE in response.text
    assert "checked" in response.text  # the selection is kept


def test_results_show_at_least_three_conditions(client):
    response = client.post("/predict", data={"symptoms": ["fever", "cough"]})
    assert response.status_code == 200
    assert response.text.count("model confidence") >= 3


def test_results_page_has_print_button(client):
    response = client.post("/predict", data={"symptoms": "fever"})
    assert "window.print()" in response.text


def test_invalid_duration_is_rejected_cleanly(client):
    response = client.post("/predict", data={"symptoms": "fever", "duration_days": "999"})
    assert response.status_code == 422


def test_api_predict_returns_conditions_with_confidence(client):
    body = client.post("/api/v1/predict", json={"symptoms": ["fever"]}).json()
    assert len(body["conditions"]) >= 3
    assert all(0 <= c["confidence"] <= 1 for c in body["conditions"])


def test_api_empty_symptoms_returns_required_message(client):
    response = client.post("/api/v1/predict", json={"symptoms": []})
    assert response.status_code == 422
    assert response.json()["message"] == messages.NO_SYMPTOMS
