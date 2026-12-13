"""The symptom vocabulary and the free-text matcher.

Matching is deliberately simple and predictable: known phrases only, longest phrase
first, with negation ("no fever") recognised when it sits directly before a symptom, or
symptoms joined by "and" or "or". A comma ends it, so a doubtful symptom is offered rather
than dropped. The patient confirms every match before it is used.
"""

import re
from pathlib import Path

import yaml

_PATH = Path(__file__).resolve().parents[2] / "data" / "mappings" / "symptoms.yaml"
VOCABULARY: list[dict] = yaml.safe_load(_PATH.read_text(encoding="utf-8"))
SYMPTOMS: dict[str, str] = {entry["tag"]: entry["label"] for entry in VOCABULARY}

# Shown as one-click pills. Everyday complaints, chosen by hand.
COMMON = (
    "fever", "cough", "headache", "sore_throat", "runny_nose",
    "body_ache", "fatigue", "vomiting", "diarrhoea", "abdominal_pain",
)

_IGNORED = {"my", "the", "a", "an", "your", "his", "her"}
_CLAUSE_BREAKS = re.compile(r"[.,;:!?\n()]+|\b(?:but|however|although|though|except)\b")
_NEGATORS = {"no", "not", "without", "never", "nor", "neither", "denies", "deny", "negative", "free"}
# A phrase containing one of these ("cannot breathe") is itself the complaint.
_OWN_NEGATION = {"no", "not", "cannot", "unable", "never", "without"}
# Words that may sit between a negator and a symptom without ending the negation.
_FILLERS = {
    "and", "or", "nor", "any", "of", "for", "even", "more", "longer", "been",
    "have", "has", "had", "having", "feel", "feeling", "felt", "get", "getting", "got",
    "sign", "signs", "symptom", "symptoms", "history", "experiencing",
}
_AFFIRMED_AFTER = (["is", "there"], ["is", "present"])
_NEGATED_AFTER = (("not", "there"), ("not", "present"), ("gone", "away"), ("gone",), ("absent",))


def _normalise(text: str) -> str:
    text = text.lower().replace("’", "'")
    text = re.sub(r"\b(?:can't|cant|can not)\b", "cannot", text)
    text = re.sub(r"\b(do|does|did|is|was|have|has|had)(?:n't|nt)\b", r"\1 not", text)
    text = text.replace("'", "")
    # "I do not think I have a fever" denies the fever.
    return re.sub(r"\b(?:do|does) not (?:think|believe) (?:that )?(?:(?:i|he|she) )?", "not ", text)


def _tokens(clause: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", clause) if t not in _IGNORED]


def _phrase_index() -> dict[tuple[str, ...], set[str]]:
    index: dict[tuple[str, ...], set[str]] = {}
    for entry in VOCABULARY:
        for phrase in (entry["label"], *entry["aliases"]):
            index.setdefault(tuple(_tokens(_normalise(phrase))), set()).add(entry["tag"])
    return index


_PHRASES = _phrase_index()
_LONGEST = max(map(len, _PHRASES))


def _negated_after(rest: list[str]) -> bool:
    """True for "fever is not there" and similar, but not "fever has gone up"."""
    if rest[:1] and rest[0] in {"is", "are", "has", "have"}:
        rest = rest[1:]
    for pattern in _NEGATED_AFTER:
        if tuple(rest[: len(pattern)]) == pattern:
            following = rest[len(pattern) : len(pattern) + 1]
            return not following or following[0] in {"and", "now"}
    return False


def extract(text: str) -> tuple[list[str], list[str]]:
    """Return (detected, negated) tags in vocabulary order."""
    detected: set[str] = set()
    negated: set[str] = set()
    for clause in _CLAUSE_BREAKS.split(_normalise(text)):
        words = _tokens(clause)
        negating, i = False, 0
        while i < len(words):
            for size in range(min(_LONGEST, len(words) - i), 0, -1):
                tags = _PHRASES.get(tuple(words[i : i + size]))
                if tags:
                    own = not _OWN_NEGATION.isdisjoint(words[i : i + size])
                    i += size
                    if own or words[i : i + 2] in _AFFIRMED_AFTER:
                        negating = False
                    (negated if negating or _negated_after(words[i:]) else detected).update(tags)
                    break
            else:
                if words[i] in _NEGATORS:
                    negating = True
                elif words[i] not in _FILLERS:
                    negating = False
                i += 1
    # A symptom both affirmed and denied is kept: the patient can still remove it.
    negated -= detected
    return [t for t in SYMPTOMS if t in detected], [t for t in SYMPTOMS if t in negated]
