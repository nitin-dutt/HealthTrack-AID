"""Usage counters held in memory. Only counts are kept, never what a patient typed."""

from collections import Counter
from threading import Lock

NAMES = ("requests", "errors", "predictions", "low_confidence", "unrecognised", "unavailable")

_counts: Counter = Counter()
_lock = Lock()


def count(name: str) -> None:
    with _lock:
        _counts[name] += 1


def snapshot() -> dict[str, int]:
    with _lock:
        return {name: _counts[name] for name in NAMES}


def reset() -> None:
    with _lock:
        _counts.clear()
