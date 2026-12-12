import shutil

import pytest

from app.model_store import MODEL_DIR, ModelUnavailableError, Predictor
from ml.common import load_conditions, load_tags


@pytest.fixture(scope="module")
def predictor():
    return Predictor()


def test_model_matches_the_current_vocabulary_and_conditions(predictor):
    assert predictor.metadata["tags"] == load_tags()
    assert set(predictor.model.classes_) == {c["id"] for c in load_conditions()}


def test_predictions_are_three_ranked_probabilities(predictor):
    scores = [c.confidence for c in predictor.predict({"fever", "cough"})]
    assert len(scores) == 3 and scores == sorted(scores, reverse=True)
    assert all(0 <= s <= 1 for s in scores)


@pytest.mark.parametrize("symptoms, expected", [
    ({"vertigo", "dizziness", "nausea"}, "vertigo"),
    ({"painful_urination", "pelvic_pain", "blood_in_urine"}, "uti"),
    ({"fever", "chills", "sweating", "headache"}, "malaria"),
    ({"yellow_skin", "dark_urine", "fatigue"}, "hepatitis_a"),
])
def test_clear_cases_rank_the_expected_condition_first(predictor, symptoms, expected):
    assert predictor.predict(symptoms)[0].id == expected


def test_tampered_model_file_is_refused(tmp_path):
    for name in ("metadata.json", "model.joblib"):
        shutil.copy(MODEL_DIR / name, tmp_path / name)
    with (tmp_path / "model.joblib").open("ab") as handle:
        handle.write(b"x")
    with pytest.raises(ModelUnavailableError, match="hash"):
        Predictor(tmp_path)


def test_missing_model_is_reported(tmp_path):
    with pytest.raises(ModelUnavailableError):
        Predictor(tmp_path)
