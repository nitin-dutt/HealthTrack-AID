import numpy as np

from ml.evaluation.confusion import heatmap_svg, shares, top_confusions


def test_confusions_are_shares_of_the_true_condition_largest_first():
    classes = np.array(["a", "b", "c"])
    y = np.array(["a", "a", "a", "a", "b", "b", "c"])
    predicted = np.array(["a", "b", "b", "c", "b", "a", "c"])
    matrix = shares(y, predicted, classes)
    assert np.allclose(matrix.sum(axis=1), 1)
    assert top_confusions(matrix, classes) == [("a", "b", 0.5), ("b", "a", 0.5), ("a", "c", 0.25)]
    assert heatmap_svg(matrix, ["A & B", "B", "C"], "t").count("<rect") == 10  # background and 9 cells
