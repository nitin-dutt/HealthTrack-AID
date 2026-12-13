"""Fixed urgent-care, crisis and see-a-doctor rules. They never depend on the model or its scores."""

import re

from app import messages
from app.services.tagging import SYMPTOMS, VOCABULARY, _normalise, extract

URGENT_TAGS = tuple(entry["tag"] for entry in VOCABULARY if entry["urgent"])

_OVERDOSE = r"overdos\w*|(?:took|taken|swallowed) too many (?:\w+ )?(?:pills?|tablets?|medicines?)"

# Emergencies the model has no symptom for, so they are matched on the words themselves.
_PHRASE_RULES = (
    ("Seizure", r"\b(?:seizures?|convulsions?|convulsing|having a fit|had a fit)\b"),
    ("Not breathing", r"\b(?:not breathing|stopped breathing)\b"),
    ("Possible overdose", rf"\b(?:{_OVERDOSE})\b"),
    ("Not responding", r"\bunresponsive\b(?! to\b)"),
    ("Bleeding in pregnancy",
     r"\bpregnan\w*\b[^.;!?]*?(?<!no )(?<!not )(?<!without )\bbleeding\b"
     r"|\bbleeding\b(?! gums)[^.;!?]*?\bpregnan\w*"),
    ("Bleeding that will not stop",
     r"\bbleeding\b[^.;!?]*?\b(?:not|wont) stop(?:ping)?\b|\bcannot stop (?:the )?bleeding\b"),
)
_HEAVY_BLEEDING = r"\b(?:heavy|severe) bleeding\b|\bbleeding (?:heavily|severely)\b"
_PERIODS = re.compile(r"\bperiods?\b|\bmenstr")
_DENIED = re.compile(r"\b(?:no|not|never|not had|not having|without)\s+(?:a\s+|any\s+)?$")
# Errs towards showing help: a denial such as "I would never kill myself" still shows it.
_SELF_HARM = re.compile(
    r"\b(?:kill(?:ing)? my ?self|suicid\w*|end(?:ing)? my life|want(?:ed|ing)? to die|do not want to live"
    r"|want(?:ed|ing)? to hurt my ?self|(?:harm|harming|cut|cutting) my ?self|self[- ]harm\w*"
    rf"|{_OVERDOSE})\b"
)


def phrase_reasons(text: str) -> list[str]:
    """Emergencies recognised from the wording alone."""
    words = _normalise(text)
    rules = _PHRASE_RULES
    # Heavy bleeding with periods is an ordinary symptom, not an emergency on its own.
    if not _PERIODS.search(words):
        rules += (("Heavy bleeding", _HEAVY_BLEEDING),)
    return [
        reason for reason, pattern in rules
        if any(not _DENIED.search(words[: match.start()]) for match in re.finditer(pattern, words))
    ]


def urgent_reasons(symptoms: set[str], severity: str | None = None, text: str = "") -> list[str]:
    """Why the patient should seek care promptly; empty when no rule applies."""
    symptoms = set(symptoms) | set(extract(text)[0])
    reasons = [SYMPTOMS[tag] for tag in URGENT_TAGS if tag in symptoms]
    if {"neck_stiffness", "fever"} <= symptoms:
        reasons.append("Stiff neck with fever")
    if "abdominal_pain" in symptoms and severity == "severe":
        reasons.append("Severe stomach pain")
    return reasons + phrase_reasons(text)


def doctor_advice(symptoms: set[str], duration_days: int | None) -> list[str]:
    """Not an emergency, but worth a visit however the model ranks things."""
    if duration_days is not None and duration_days >= 14 and {"cough", "fever"} & symptoms:
        return [messages.TB_ADVICE]
    return []


def is_crisis(text: str) -> bool:
    """True when the words suggest self-harm or suicide."""
    return bool(_SELF_HARM.search(_normalise(text)))
