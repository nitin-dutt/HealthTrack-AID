from ml.common import load_config
from ml.evaluation.evaluate import gate_failures

GOOD = {"top3_accuracy": 0.99, "top3_two_symptoms": 0.88, "macro_f1": 0.93, "ece": 0.01}


def test_quality_gate_passes_good_metrics():
    assert gate_failures(GOOD, load_config()["quality_gate"]) == []


def test_quality_gate_reports_each_failure():
    bad = {**GOOD, "top3_two_symptoms": 0.5, "ece": 0.2}
    failures = gate_failures(bad, load_config()["quality_gate"])
    assert len(failures) == 2


def test_committed_model_still_passes_its_gate():
    from app.model_store import Predictor

    assert gate_failures(Predictor().metadata["metrics"]["test"], load_config()["quality_gate"]) == []
