"""Matching of everyday wording with a local Hugging Face embedding model.

On when the model is installed; HEALTHTRACK_HF=0 switches it off. It only looks at phrases the alias list did not recognise,
skips any clause containing a negation, and its matches are confirmed by the patient.
Nothing is sent anywhere: the model runs on this machine.
"""

import logging
import os
import re
from functools import lru_cache

import numpy as np

from app.services.safety import phrase_reasons
from app.services.tagging import _CLAUSE_BREAKS, _NEGATORS, VOCABULARY, _normalise, extract

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
THRESHOLD = 0.60  # chosen with ml.training.tune_semantic, see reports/semantic_tuning.md

_FILLERS = {"i", "ive", "im", "have", "has", "had", "been", "am", "my", "me", "really", "very", "also", "so",
            "lately", "sometimes", "a", "an", "the"}
logger = logging.getLogger(__name__)


def candidate_parts(text: str) -> list[str]:
    """Phrases worth matching: not negated, and not already understood by the alias list."""
    parts = []
    for clause in _CLAUSE_BREAKS.split(_normalise(text)):
        if _NEGATORS & set(re.findall(r"[a-z]+", clause)):
            continue
        for piece in re.split(r"\band\b", clause):
            words = [w for w in re.findall(r"[a-z0-9]+", piece) if w not in _FILLERS]
            # Emergency wording gets its warning, never a guessed everyday symptom.
            if len(words) >= 2 and not any(extract(piece)) and not phrase_reasons(piece):
                parts.append(" ".join(words))
    return parts


class SemanticMatcher:
    def __init__(self, encode, threshold: float = THRESHOLD):
        """`encode` turns a list of strings into unit-length vectors, one per row."""
        self.encode, self.threshold = encode, threshold
        pairs = [(phrase, e["tag"]) for e in VOCABULARY for phrase in (e["label"], *e["aliases"])]
        self.tags = [tag for _, tag in pairs]
        self.vectors = np.asarray(encode([phrase for phrase, _ in pairs]))

    def suggest(self, text: str, exclude: set[str] = frozenset()) -> list[str]:
        parts = candidate_parts(text)
        if not parts:
            return []
        similarity = np.asarray(self.encode(parts)) @ self.vectors.T
        best = similarity.argmax(axis=1)
        found = {self.tags[i] for row, i in enumerate(best) if similarity[row, i] >= self.threshold}
        return [e["tag"] for e in VOCABULARY if e["tag"] in found - set(exclude)]


def load_encoder(local_only: bool = True):
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(MODEL_NAME, revision=MODEL_REVISION, local_files_only=local_only)
    return lambda texts: model.encode(texts, normalize_embeddings=True, show_progress_bar=False)


@lru_cache(maxsize=1)
def get_matcher() -> SemanticMatcher | None:
    """None when switched off or unavailable; the app then uses the alias list alone."""
    if os.environ.get("HEALTHTRACK_HF") == "0":
        return None
    try:
        return SemanticMatcher(load_encoder())
    except Exception:
        logger.exception("Hugging Face matching unavailable, using the alias list only")
        return None
