import pytest
from fastapi.testclient import TestClient

from app import messages
from app.main import create_app
from app.model_store import ModelUnavailableError, get_predictor
from app.services.safety import is_crisis, urgent_reasons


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


# Phrases a reviewer found slipping past the warnings.
@pytest.mark.parametrize("text", [
    "coughing up blood", "I threw up blood", "face is drooping and speech is slurred", "seizure",
    "my child is not breathing", "my child isn't breathing", "he is unconscious",
])
def test_emergency_wording_raises_a_warning(text):
    assert urgent_reasons(set(), text=text), text


@pytest.mark.parametrize("text", ["no seizure", "never had a fit", "I have a cough", "I fit into my clothes"])
def test_ordinary_or_denied_wording_raises_none(text):
    assert urgent_reasons(set(), text=text) == []


@pytest.mark.parametrize("text", [
    "I want to kill myself and I have a headache", "I feel suicidal", "I don't want to live", "I want to die",
])
def test_self_harm_shows_the_helpline_on_every_path(text):
    assert is_crisis(text)
    client = TestClient(create_app())
    assert messages.CRISIS in client.post("/extract", data={"description": text}).text
    body = client.post("/api/v1/extract", json={"text": text}).json()
    assert body["crisis"] is True


def test_ordinary_text_is_not_a_crisis():
    assert not is_crisis("I hurt myself falling and my headache is killing me")


@pytest.mark.parametrize("text", ["seizure", "coughing up blood"])
def test_warning_shows_even_when_nothing_can_be_predicted(text):
    client = TestClient(create_app())
    assert messages.URGENT in client.post("/extract", data={"description": text}).text
    assert client.post("/api/v1/extract", json={"text": text}).json()["urgent"]
