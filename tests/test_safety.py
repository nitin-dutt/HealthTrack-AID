import pytest
from fastapi.testclient import TestClient

from app import messages
from app.main import create_app
from app.model_store import ModelUnavailableError, get_predictor
from app.services.safety import urgent_reasons


@pytest.mark.parametrize("symptoms, severity, expected", [
    ({"chest_pain"}, None, ["Chest pain"]),
    ({"blood_in_stool", "fever"}, None, ["Blood in stool"]),
    ({"neck_stiffness", "fever"}, None, ["Stiff neck with fever"]),
    ({"abdominal_pain"}, "severe", ["Severe stomach pain"]),
    ({"abdominal_pain"}, "mild", []),
    ({"neck_stiffness"}, None, []),
    ({"cough", "runny_nose"}, None, []),
])
def test_urgent_rules(symptoms, severity, expected):
    assert urgent_reasons(symptoms, severity) == expected


def test_results_show_the_warning_only_when_a_rule_applies():
    client = TestClient(create_app())
    assert messages.URGENT in client.post("/predict", data={"symptoms": ["chest_pain"]}).text
    assert messages.URGENT not in client.post("/predict", data={"symptoms": ["cough"]}).text


def test_warning_survives_a_model_failure():
    class Broken:
        def predict(self, symptoms, top_k=3):
            raise ModelUnavailableError

    app = create_app()
    app.dependency_overrides[get_predictor] = Broken
    response = TestClient(app).post("/predict", data={"symptoms": ["fainting"]})
    assert response.status_code == 503 and messages.URGENT in response.text


def test_api_lists_urgent_reasons():
    body = TestClient(create_app()).post("/api/v1/predict", json={"symptoms": ["coughing_blood"]}).json()
    assert body["urgent"] == ["Coughing blood"]
