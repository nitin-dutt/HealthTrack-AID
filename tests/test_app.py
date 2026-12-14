import re

import pytest
from fastapi.testclient import TestClient

from app import messages
from app.main import create_app
from app.model_store import ModelUnavailableError, UnavailablePredictor, get_predictor
from app.services.tagging import SYMPTOMS
from app.templating import percent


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


def _checked(response):
    return re.findall(r'value="(\w+)"[^>]*? checked>', response.text)


def test_form_page_loads(client):
    assert client.get("/").status_code == 200


def test_empty_submission_shows_required_message(client):
    response = client.post("/predict", data={})
    assert response.status_code == 422
    assert messages.NO_SYMPTOMS in response.text


def test_unrecognised_text_shows_required_message(client):
    response = client.post("/extract", data={"description": "zzzz qqqq"})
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


def test_empty_main_form_shows_required_message(client):
    response = client.post("/extract", data={})
    assert response.status_code == 422
    assert messages.NO_SYMPTOMS in response.text


def test_only_negated_text_shows_required_message(client):
    response = client.post("/extract", data={"description": "no fever"})
    assert response.status_code == 422
    assert messages.UNAVAILABLE in response.text
    assert messages.UNRECOGNISED_HINT in _text(response)


def test_text_is_confirmed_before_predicting(client):
    response = client.post("/extract", data={"description": "loose motions, no fever"})
    assert response.status_code == 200
    assert 'action="/predict"' in response.text
    assert "model confidence" not in response.text
    assert _checked(response) == ["diarrhoea"]
    assert "you do not have it: Fever" in response.text


def test_picked_symptoms_are_kept_alongside_detected_ones(client):
    response = client.post("/extract", data={"symptoms": "cough", "description": "I have a headache"})
    assert _checked(response) == ["headache", "cough"]


def test_picker_only_submission_skips_confirmation(client):
    response = client.post("/extract", data={"symptoms": "fever"})
    assert "model confidence" in response.text


def test_prediction_uses_only_confirmed_symptoms(client):
    data = {"symptoms": "cough", "description": "chest pain and fever"}
    response = client.post("/predict", data=data)
    used = response.text.split("<dt>Symptoms</dt>")[1].split("</dd>")[0]
    assert used.replace("<dd>", "").strip() == "Cough"


def test_description_and_input_are_escaped(client):
    response = client.post("/extract", data={"description": "fever <script>alert(1)</script>"})
    assert "<script>alert(1)" not in response.text


def test_multiline_description_at_the_limit_is_accepted(client):
    description = "fever\r\n" * 166
    assert client.post("/extract", data={"description": description}).status_code == 200


def test_api_extract_returns_detected_and_negated(client):
    body = client.post("/api/v1/extract", json={"text": "no fever but cough"}).json()
    assert [t["tag"] for t in body["detected"]] == ["cough"]
    assert [t["tag"] for t in body["negated"]] == ["fever"]


def test_two_symptoms_are_marked_low_confidence_with_follow_ups(client):
    response = client.post("/predict", data={"symptoms": ["fever", "cough"]})
    assert messages.LOW_CONFIDENCE in response.text
    pills = re.findall(r'class="pill" name="symptoms" value="(\w+)"', response.text)
    assert len(pills) == 4 and not {"fever", "cough"} & set(pills)


def test_clicking_a_follow_up_adds_it_and_keeps_the_details(client):
    data = {"symptoms": ["fever", "cough", "night_sweats"], "duration_days": "4", "severity": "mild"}
    response = client.post("/predict", data=data)
    assert response.status_code == 200
    assert "Night sweats" in response.text and "4 days" in response.text and "Mild" in response.text


def test_clear_case_has_no_low_confidence_note(client):
    response = client.post("/predict", data={"symptoms": ["fever", "chills", "sweating", "headache"]})
    assert messages.LOW_CONFIDENCE not in response.text


def test_denied_symptom_is_never_suggested(client):
    first = client.post("/predict", data={"symptoms": ["fever", "cough"]})
    suggested = re.findall(r'class="pill" name="symptoms" value="(\w+)"', first.text)[0]
    label = SYMPTOMS[suggested].lower()
    again = client.post("/predict", data={"symptoms": ["fever", "cough"], "description": f"no {label}"})
    assert f'class="pill" name="symptoms" value="{suggested}"' not in again.text


def test_api_reports_low_confidence_and_follow_ups(client):
    body = client.post("/api/v1/predict", json={"symptoms": ["fever"]}).json()
    assert body["low_confidence"] is True and body["follow_ups"]


@pytest.mark.parametrize("score, shown", [(1.0, ">99%"), (0.995, ">99%"), (0.99, "99%"), (0.5, "50%"), (0.004, "<1%"), (0.0, "<1%")])
def test_confidence_never_reads_as_certainty(score, shown):
    assert percent(score) == shown


def test_every_page_offers_three_sizes_with_medium_as_default(client):
    for response in (client.get("/"), client.post("/predict", data={"symptoms": "fever"})):
        assert 'data-size="medium"' in response.text
        assert all(f'data-set-size="{size}"' in response.text for size in ("small", "medium", "large"))
    assert client.get("/static/size.js").status_code == 200


def test_confirmation_sits_next_to_the_button(client):
    page = client.post("/extract", data={"description": "I have a headache"}).text
    assert page.index("How bad is it?") < page.index("Please check this is right") < page.index("Yes, show results")


def test_the_in_page_check_uses_the_api(client):
    body = client.post("/api/v1/extract", json={"text": "I have fever and loose motions, no cough"}).json()
    assert [t["tag"] for t in body["detected"]] == ["fever", "diarrhoea"]
    assert [t["tag"] for t in body["negated"]] == ["cough"]
    assert client.get("/static/confirm.js").status_code == 200


def test_the_page_carries_the_messages_and_hooks_the_script_needs(client):
    page = client.get("/").text
    assert f'data-empty-message="{messages.NO_SYMPTOMS}"' in page
    for hook in ('id="symptom-form"', 'id="notice-slot"', 'id="description"', 'id="all-symptoms"',
                 "data-urgent-message=", "data-crisis-message="):
        assert hook in page


def test_api_wrong_types_use_the_documented_error_shape(client):
    body = client.post("/api/v1/predict", json={"symptoms": "fever"}).json()
    assert body["code"] == "invalid_input" and body["message"] == messages.INVALID_REQUEST
    assert body["hint"].startswith("symptoms")


def test_doubting_a_symptom_does_not_add_it(client):
    body = client.post("/api/v1/extract", json={"text": "I have a cough. I do not think I have a fever"}).json()
    assert [t["tag"] for t in body["detected"]] == ["cough"]


def test_form_warns_up_front_when_the_model_failed_to_load(app, client):
    assert messages.MODEL_DOWN.split(".")[0] not in _text(client.get("/"))
    app.dependency_overrides[get_predictor] = UnavailablePredictor
    page = _text(client.get("/"))
    assert messages.MODEL_DOWN in page and "Show results" in page  # urgent warnings still work


def test_each_condition_offers_common_symptoms_not_yet_mentioned(client):
    body = client.post("/api/v1/predict", json={"symptoms": ["fever", "cough"]}).json()
    for condition in body["conditions"]:
        tags = [t["tag"] for t in condition["also_common"]]
        assert 1 <= len(tags) <= 5 and not {"fever", "cough"} & set(tags)
        assert not {t["tag"] for t in body["follow_ups"]} & set(tags)


def test_denied_symptoms_are_not_offered_back(client):
    page = client.post("/predict", data={"symptoms": "cough", "description": "no fever"}).text
    assert "Also common with this" in page and 'value="fever"' not in page


@pytest.mark.parametrize(("path", "body"), [
    ("/api/v1/predict", {"symptoms": ["fever"], "symptom": "cough"}),
    ("/api/v1/extract", {"text": "fever", "extra": 1}),
])
def test_api_rejects_unknown_fields(client, path, body):
    response = client.post(path, json=body)
    assert response.status_code == 422
    assert response.json()["code"] == "invalid_input"


def test_favicon_is_linked_and_served(client):
    assert 'href="/static/favicon.svg"' in client.get("/").text
    assert client.get("/static/favicon.svg").status_code == 200
