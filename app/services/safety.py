"""Fixed urgent-care rules. They never depend on the model or its scores."""

from app.services.tagging import SYMPTOMS, VOCABULARY

URGENT_TAGS = tuple(entry["tag"] for entry in VOCABULARY if entry["urgent"])


def urgent_reasons(symptoms: set[str], severity: str | None = None) -> list[str]:
    """Why the patient should seek care promptly; empty when no rule applies."""
    reasons = [SYMPTOMS[tag] for tag in URGENT_TAGS if tag in symptoms]
    if {"neck_stiffness", "fever"} <= symptoms:
        reasons.append("Stiff neck with fever")
    if "abdominal_pain" in symptoms and severity == "severe":
        reasons.append("Severe stomach pain")
    return reasons
