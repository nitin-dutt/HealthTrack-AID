import numpy as np

from app.services import prediction, semantic
from app.services.semantic import SemanticMatcher, candidate_parts

VOCAB = [phrase for e in semantic.VOCABULARY for phrase in (e["label"], *e["aliases"])]


def fake_encode(texts):
    """Stands in for the model: "on fire" means the same as "Fever", all else is unrelated."""
    vectors = np.zeros((len(texts), 2))
    for row, text in enumerate(texts):
        vectors[row] = [1, 0] if text in ("Fever", "on fire") else [0, 1 if text in VOCAB else -1]
    return vectors


def test_negated_clauses_are_never_guessed():
    assert candidate_parts("I am not on fire") == []
    assert candidate_parts("no shivers and on fire") == []


def test_phrases_the_alias_list_knows_are_left_to_it():
    assert candidate_parts("I have a fever") == []


def test_guesses_respect_the_threshold_and_exclusions():
    matcher = SemanticMatcher(fake_encode, threshold=0.6)
    assert matcher.suggest("I am on fire") == ["fever"]
    assert matcher.suggest("I am on fire", exclude={"fever"}) == []
    assert matcher.suggest("visiting my aunt") == []


def test_guesses_are_reported_separately(monkeypatch):
    monkeypatch.setattr(prediction, "get_matcher", lambda: SemanticMatcher(fake_encode, threshold=0.6))
    found = prediction.read_description("I am on fire", [])
    assert [t.tag for t in found.guessed] == ["fever"] == [t.tag for t in found.detected]


def test_matching_can_be_switched_off(monkeypatch):
    monkeypatch.setenv("HEALTHTRACK_HF", "0")
    semantic.get_matcher.cache_clear()
    assert semantic.get_matcher() is None
