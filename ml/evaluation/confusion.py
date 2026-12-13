"""Which conditions get mistaken for which: cross-validation on the training split only."""

import hashlib
import json
import sys
from xml.sax.saxutils import escape

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix
from sklearn.naive_bayes import BernoulliNB

from app.model_store import MODEL_DIR
from ml.common import PROCESSED, REPORTS, ROOT, load_config
from ml.training.train import cross_validate, grouped_splits

IMAGES = ROOT / "docs" / "images"


def shares(y: np.ndarray, predicted: np.ndarray, classes: np.ndarray) -> np.ndarray:
    """Rows are the true condition, columns the first-ranked one; each row adds up to 1."""
    return confusion_matrix(y, predicted, labels=classes, normalize="true")


def top_confusions(matrix: np.ndarray, classes: np.ndarray, limit: int = 8) -> list[tuple[str, str, float]]:
    """The largest mistakes, as (true condition, condition ranked first instead, share of rows)."""
    wrong = matrix.copy()
    np.fill_diagonal(wrong, 0)
    order = np.argsort(-wrong, axis=None, kind="stable")[:limit]
    pairs = (np.unravel_index(i, wrong.shape) for i in order)
    return [(str(classes[a]), str(classes[b]), float(wrong[a, b])) for a, b in pairs if wrong[a, b] > 0]


def heatmap_svg(matrix: np.ndarray, labels: list[str], title: str) -> str:
    cell, left, top = 24, 210, 240
    size = cell * len(labels)
    width, height = left + size + 90, top + size + 40
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'font-family="Segoe UI, Arial, sans-serif" font-size="12" fill="#17252b">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="12" y="24" font-size="16" font-weight="600">{escape(title)}</text>',
        '<text x="12" y="44">Rows: true condition. Columns: ranked first. Numbers: percent of the row.</text>',
    ]
    for i, label in enumerate(labels):
        middle = i * cell + cell / 2
        out.append(f'<text x="{left - 8}" y="{top + middle + 4:.0f}" text-anchor="end">{escape(label)}</text>')
        out.append(f'<text transform="translate({left + middle + 4:.0f},{top - 8}) rotate(-60)">{escape(label)}</text>')
    for row, values in enumerate(matrix):
        for column, value in enumerate(values):
            x, y = left + column * cell, top + row * cell
            base = (15, 94, 110) if row == column else (176, 72, 32)
            strength = float(value) ** 0.5
            colour = "#" + "".join(f"{round(255 + (part - 255) * strength):02x}" for part in base)
            out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{colour}" stroke="#e3e9eb"/>')
            if value >= 0.01:
                ink = "#ffffff" if strength > 0.55 else "#17252b"
                out.append(f'<text x="{x + cell / 2:.0f}" y="{y + cell / 2 + 4:.0f}" text-anchor="middle" '
                           f'font-size="10" fill="{ink}">{value * 100:.0f}</text>')
    return "\n".join(out + ["</svg>"]) + "\n"


def main() -> None:
    config = load_config()
    metadata = json.loads((MODEL_DIR / "metadata.json").read_text(encoding="utf-8"))
    path = PROCESSED / "train.parquet"
    if hashlib.sha256(path.read_bytes()).hexdigest() != metadata["data_sha256"]:
        sys.exit("the model was not trained on the current data: run `python -m ml.training.train`")
    if metadata["algorithm"] != "naive_bayes" or metadata["calibration"]:
        sys.exit("update ml.evaluation.confusion for the newly selected model")
    train = pd.read_parquet(path)
    X = train[metadata["tags"]].to_numpy(dtype="int8")
    y = train["condition"].to_numpy(dtype=object).astype(str)
    groups = train["group"].to_numpy(dtype=object).astype(str)
    splits = grouped_splits(X, y, groups, config["cv_folds"], config["seed"])
    _, full, short = cross_validate(BernoulliNB(**metadata["params"]), X, y, groups, splits, None, config)

    classes = np.unique(y)
    names = [metadata["conditions"][c] for c in classes]
    lines = [
        "# Confusion analysis", "",
        f"Out-of-fold predictions from {config['cv_folds']}-fold grouped cross-validation on {len(train):,} "
        "training rows. The test split is not used.", "",
    ]
    for key, probabilities, heading in (("all", full, "All symptoms"), ("two", short, "Two symptoms")):
        predicted = classes[probabilities.argmax(axis=1)]
        matrix = shares(y, predicted, classes)
        (IMAGES / f"confusion-{key}-symptoms.svg").write_text(
            heatmap_svg(matrix, names, f"Confusion matrix: {heading.lower()}"), encoding="utf-8")
        lines += [
            f"## {heading}", "",
            f"Ranked first correctly: {(predicted == y).mean():.1%}.", "",
            f"![Confusion matrix, {heading.lower()}](../docs/images/confusion-{key}-symptoms.svg)", "",
            "| True condition | Ranked first instead | Share of its rows |", "|---|---|---|",
            *[f"| {metadata['conditions'][a]} | {metadata['conditions'][b]} | {share:.0%} |"
              for a, b, share in top_confusions(matrix, classes)], "",
        ]
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "confusion.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
