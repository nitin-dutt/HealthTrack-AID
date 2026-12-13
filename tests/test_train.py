import numpy as np

from ml.training.train import mean_reciprocal_rank, recall_by_condition

CLASSES = np.array(["a", "b", "c"])
# row 1: a ranked 1st, row 2: a ranked 2nd, row 3: c ranked 3rd
PROBABILITIES = np.array([[0.7, 0.2, 0.1], [0.3, 0.6, 0.1], [0.5, 0.4, 0.1]])
TRUTH = np.array(["a", "a", "c"])


def test_mean_reciprocal_rank():
    assert mean_reciprocal_rank(PROBABILITIES, CLASSES, TRUTH) == (1 + 1 / 2 + 1 / 3) / 3


def test_recall_by_condition():
    top1 = recall_by_condition(PROBABILITIES[[0, 1, 2]], CLASSES, TRUTH, 1)
    assert top1["a"] == 0.5 and top1["c"] == 0.0
    top2 = recall_by_condition(PROBABILITIES, CLASSES, TRUTH, 2)
    assert top2["a"] == 1.0 and top2["c"] == 0.0
