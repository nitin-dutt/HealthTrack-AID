"""Predictor interface.

StubPredictor is a placeholder for the trained model: it ranks three fixed conditions
by symptom overlap so the whole request path can be built and tested first.
"""

from app.schemas import ConditionScore

SYMPTOMS: dict[str, str] = {
    "fever": "Fever",
    "cough": "Cough",
    "headache": "Headache",
    "sore_throat": "Sore throat",
    "runny_nose": "Runny nose",
    "nausea": "Nausea",
    "diarrhoea": "Diarrhoea",
    "body_ache": "Body ache",
}

_PROFILES = {
    "common_cold": ("Common cold", {"cough", "sore_throat", "runny_nose"}),
    "flu": ("Flu", {"fever", "cough", "headache", "body_ache"}),
    "gastroenteritis": ("Gastroenteritis", {"nausea", "diarrhoea", "fever"}),
}


class ModelUnavailableError(Exception):
    """The model is missing, corrupt or failed to predict."""


class StubPredictor:
    version = "stub-0"

    def predict(self, symptoms: set[str], top_k: int = 3) -> list[ConditionScore]:
        raw = {cid: 1 + len(symptoms & tags) for cid, (_, tags) in _PROFILES.items()}
        total = sum(raw.values())
        ranked = sorted(raw, key=raw.get, reverse=True)[:top_k]
        return [
            ConditionScore(
                id=cid,
                label=_PROFILES[cid][0],
                confidence=raw[cid] / total,
                matched_symptoms=sorted(SYMPTOMS[t] for t in symptoms & _PROFILES[cid][1]),
            )
            for cid in ranked
        ]


def get_predictor() -> StubPredictor:
    return StubPredictor()
