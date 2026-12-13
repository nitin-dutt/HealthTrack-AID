"""Fixed urgent-care and crisis rules. They never depend on the model or its scores."""

import re

from app.services.tagging import SYMPTOMS, VOCABULARY, _normalise, extract

URGENT_TAGS = tuple(entry["tag"] for entry in VOCABULARY if entry["urgent"])

# Emergencies the model has no symptom for, so they are matched on the words themselves.
_PHRASE_RULES = (
    ("Seizure", r"\b(?:seizures?|convulsions?|convulsing|having a fit|had a fit)\b"),
    ("Not breathing", r"\b(?:not breathing|stopped breathing)\b"),
)
_DENIED = re.compile(r"\b(?:no|never|not had|not having|without)\s+(?:a\s+|any\s+)?$")
# Errs towards showing help: a denial such as "I would never kill myself" still shows it.
_SELF_HARM = re.compile(
    r"\b(?:kill(?:ing)? my ?self|suicid\w*|end(?:ing)? my life|want(?:ed|ing)? to die|do not want to live"
    r"|want(?:ed|ing)? to hurt my ?self|(?:harm|harming|cut|cutting) my ?self|self[- ]harm\w*)\b"
)


def urgent_reasons(symptoms: set[str], severity: str | None = None, text: str = "") -> list[str]:
    """Why the patient should seek care promptly; empty when no rule applies."""
    symptoms = set(symptoms) | set(extract(text)[0])
    words = _normalise(text)
    reasons = [SYMPTOMS[tag] for tag in URGENT_TAGS if tag in symptoms]
    if {"neck_stiffness", "fever"} <= symptoms:
        reasons.append("Stiff neck with fever")
    if "abdominal_pain" in symptoms and severity == "severe":
        reasons.append("Severe stomach pain")
    for reason, pattern in _PHRASE_RULES:
        if any(not _DENIED.search(words[: match.start()]) for match in re.finditer(pattern, words)):
            reasons.append(reason)
    return reasons


def is_crisis(text: str) -> bool:
    """True when the words suggest self-harm or suicide."""
    return bool(_SELF_HARM.search(_normalise(text)))
