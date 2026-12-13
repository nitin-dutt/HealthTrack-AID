import pandas as pd

from ml.preprocessing.eda import describe


def test_analysis_reports_every_condition_and_its_source():
    train = pd.DataFrame(
        {"condition": ["a", "a", "b"], "source": ["dataset", "dataset", "generated"], "t1": [1, 1, 0], "t2": [0, 1, 1]}
    )
    text = describe(train, ["t1", "t2"])
    assert "| a | 2 | dataset | t1 100%" in text
    assert "| b | 1 | generated | t2 100%" in text
    assert "Mostly dataset: t1" in text
