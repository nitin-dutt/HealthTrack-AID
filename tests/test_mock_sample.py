import csv

import pandas as pd

from ml.common import DATA, load_conditions
from ml.preprocessing.mock_sample import typical_rows


def test_the_typical_row_uses_the_commonest_symptoms():
    train = pd.DataFrame({
        "condition": ["x"] * 3, "source": ["dataset"] * 3,
        "a": [1, 1, 1], "b": [1, 1, 1], "c": [1, 1, 0], "d": [0, 0, 1],
    })
    sample = typical_rows(train, ["a", "b", "c", "d"], {t: t.upper() for t in "abcd"}, {"x": "X"})
    assert sample.to_dict("records") == [{"condition": "X", "symptoms": "A, B, C", "source": "dataset"}]


def test_the_committed_sample_covers_every_condition():
    with (DATA / "mock" / "sample.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert [r["condition"] for r in rows] == [c["label"] for c in load_conditions()]
    assert all(r["symptoms"] and r["source"] in {"dataset", "generated"} for r in rows)
