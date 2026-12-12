import pytest

from app.services.tagging import COMMON, SYMPTOMS, VOCABULARY, extract
from ml.common import load_tags

PHRASES: dict[str, set[str]] = {}
for _entry in VOCABULARY:
    for _phrase in (_entry["label"], *_entry["aliases"]):
        PHRASES.setdefault(_phrase.lower(), set()).add(_entry["tag"])


def test_vocabulary_matches_the_model_features():
    assert list(SYMPTOMS) == load_tags()
    assert set(COMMON) <= set(SYMPTOMS)


@pytest.mark.parametrize("phrase", sorted(PHRASES))
def test_every_label_and_alias_finds_exactly_its_own_tags(phrase):
    detected, negated = extract(f"I have {phrase}")
    assert set(detected) == PHRASES[phrase]
    assert negated == []


def test_only_cough_and_cold_phrases_belong_to_two_symptoms():
    shared = {p for p, tags in PHRASES.items() if len(tags) > 1}
    assert shared == {"cough with phlegm", "wet cough", "cold and cough", "cough and cold", "cold and fever", "fever and cold"}


@pytest.mark.parametrize(
    "text, detected, negated",
    [
        ("Fever and loose motions since two days", ["fever", "diarrhoea"], []),
        ("no fever", [], ["fever"]),
        ("no fever, can't breathe", ["breathlessness"], ["fever"]),
        ("no fever and cannot breathe", ["breathlessness"], ["fever"]),
        ("no fever, no appetite", ["appetite_loss"], ["fever"]),
        ("I have cold hands", ["cold_intolerance"], []),
        ("cold sweats", ["sweating"], []),
        ("no cough and fever is there", ["fever"], ["cough"]),
        ("I have cold and fever", ["fever", "runny_nose"], []),
        ("I have cold and cough", ["cough", "runny_nose"], []),
        ("No fever but I have a cough", ["cough"], ["fever"]),
        ("no fever, chills or cough", ["chills", "cough"], ["fever"]),
        ("no fever or chills or cough", [], ["fever", "chills", "cough"]),
        ("no fever, chest pain", ["chest_pain"], ["fever"]),
        ("no vomiting, loose motions", ["diarrhoea"], ["vomiting"]),
        ("no fever, I have a cough", ["cough"], ["fever"]),
        ("No. Fever since Monday", ["fever"], []),
        ("I don't have any headache", [], ["headache"]),
        ("I haven’t had a fever", [], ["fever"]),
        ("without any sign of rash", [], ["skin_rash"]),
        ("fever is not there, only headache", ["headache"], ["fever"]),
        ("my cough has gone", [], ["cough"]),
        ("my fever has gone up", ["fever"], []),
        ("not feeling well, headache", ["headache"], []),
        ("never had such a headache", ["headache"], []),
        ("no relief from cough", ["cough"], []),
        ("no fever yesterday, fever today", ["fever"], []),
    ],
)
def test_negation(text, detected, negated):
    assert extract(text) == (detected, negated)


@pytest.mark.parametrize(
    "text, tag",
    [
        ("I can't breathe", "breathlessness"),
        ("cant breathe properly", "breathlessness"),
        ("I am not able to breathe", "breathlessness"),
        ("no appetite", "appetite_loss"),
        ("not hungry at all", "appetite_loss"),
        ("no energy", "fatigue"),
        ("pain in my chest", "chest_pain"),
        ("menstrual cramps", "period_pain"),
        ("stomach cramps", "abdominal_pain"),
        ("blood in vomit", "vomiting_blood"),
        ("weakness on one side", "one_sided_weakness"),
    ],
)
def test_the_longer_phrase_wins(text, tag):
    assert extract(text) == ([tag], [])


@pytest.mark.parametrize("text", ["", "zzzz qqqq", "gasoline coughdrop", "my temperature is normal"])
def test_nothing_is_invented(text):
    assert extract(text) == ([], [])
