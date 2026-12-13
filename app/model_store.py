"""Load the trained model once, verify its hash, and turn symptoms into ranked conditions."""

import hashlib
import json
import logging
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np

from app.schemas import ConditionScore
from app.services.tagging import SYMPTOMS

MODEL_DIR = Path(__file__).resolve().parents[1] / "models"
logger = logging.getLogger(__name__)


class ModelUnavailableError(Exception):
    """The model is missing, corrupt or failed to predict."""


def separating_symptoms(
    shares: dict, conditions: list[ConditionScore], selected: set[str], limit: int = 4
) -> list[str]:
    """Symptoms whose frequency differs most between the shown conditions.

    Asking about these is the quickest way to tell the conditions apart. Each condition
    counts in proportion to its score, with a floor so the runners-up are not ignored.
    """
    weights = [c.confidence + 0.05 for c in conditions]
    total = sum(weights)
    candidates = {tag for c in conditions for tag in shares[c.id]} - selected

    def spread(tag: str) -> float:
        values = [shares[c.id].get(tag, 0.0) for c in conditions]
        mean = sum(w * v for w, v in zip(weights, values, strict=True)) / total
        return sum(w * (v - mean) ** 2 for w, v in zip(weights, values, strict=True)) / total

    return sorted(candidates, key=lambda tag: (-spread(tag), tag))[:limit]


class Predictor:
    def __init__(self, directory: Path = MODEL_DIR):
        try:
            self.metadata = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
            content = (directory / "model.joblib").read_bytes()
            # joblib executes code when loading, so only load the exact file that was trained.
            if hashlib.sha256(content).hexdigest() != self.metadata["model_sha256"]:
                raise ModelUnavailableError("model file does not match its recorded hash")
            self.model = joblib.load(directory / "model.joblib")
        except ModelUnavailableError:
            raise
        except Exception as exc:
            raise ModelUnavailableError("model could not be loaded") from exc
        self.version = self.metadata["model_version"]
        self.low_confidence_threshold = self.metadata["low_confidence_threshold"]

    def follow_ups(self, conditions: list[ConditionScore], selected: set[str]) -> list[str]:
        return separating_symptoms(self.metadata["condition_symptoms"], conditions, selected)

    def typical(self, condition_id: str, exclude: set[str], limit: int = 5) -> list[str]:
        """The condition's most frequent symptoms in the training data, leaving out `exclude`."""
        shares = self.metadata["condition_symptoms"][condition_id]
        return sorted(set(shares) - exclude, key=lambda tag: (-shares[tag], tag))[:limit]

    def predict(self, symptoms: set[str], top_k: int = 3) -> list[ConditionScore]:
        try:
            features = np.array([[int(tag in symptoms) for tag in self.metadata["tags"]]], dtype="int8")
            scores = self.model.predict_proba(features)[0]
            ranked = np.argsort(scores)[::-1][:top_k]
            results = []
            for index in ranked:
                condition = str(self.model.classes_[index])
                typical = set(self.metadata["condition_symptoms"][condition])
                results.append(ConditionScore(
                    id=condition,
                    label=self.metadata["conditions"][condition],
                    confidence=min(float(scores[index]), 1.0),
                    matched_symptoms=sorted(SYMPTOMS[t] for t in symptoms & typical),
                ))
            return results
        except Exception as exc:
            raise ModelUnavailableError("prediction failed") from exc


class UnavailablePredictor:
    """Stands in when loading fails, so the app still starts and explains the problem."""

    version = "unavailable"

    def predict(self, symptoms: set[str], top_k: int = 3) -> list[ConditionScore]:
        raise ModelUnavailableError


@lru_cache(maxsize=1)
def get_predictor() -> Predictor | UnavailablePredictor:
    try:
        return Predictor()
    except ModelUnavailableError:
        logger.exception("model unavailable")
        return UnavailablePredictor()
