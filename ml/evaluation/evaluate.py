"""Score the saved model on the held-out test split and apply the quality gate."""

import hashlib
import json
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, log_loss

from app.model_store import MODEL_DIR, Predictor
from ml.common import PROCESSED, REPORTS, load_config
from ml.training.train import calibration_error, keep_random_symptoms, mean_reciprocal_rank, recall_by_condition


def score(full: np.ndarray, short: np.ndarray, classes: np.ndarray, y: np.ndarray, top_k: int) -> dict:
    def top(probabilities, k):
        ranked = classes[np.argsort(-probabilities, axis=1, kind="stable")[:, :k]]
        return float((ranked == y[:, None]).any(axis=1).mean())

    predicted = classes[full.argmax(axis=1)]
    return {
        "top1_accuracy": top(full, 1),
        "top3_accuracy": top(full, top_k),
        "top3_two_symptoms": top(short, top_k),
        "macro_f1": float(f1_score(y, predicted, labels=np.unique(y), average="macro", zero_division=0)),
        "ece": calibration_error(full, predicted == y),
        "mrr": mean_reciprocal_rank(full, classes, y),
        "mrr_two_symptoms": mean_reciprocal_rank(short, classes, y),
        "log_loss_two_symptoms": float(log_loss(y, short, labels=classes)),
    }


def gate_failures(metrics: dict, gate: dict) -> list[str]:
    failures = [
        f"{name} {metrics[name]:.4f} is below {gate[name + '_min']}"
        for name in ("top3_accuracy", "top3_two_symptoms", "macro_f1")
        if metrics[name] < gate[name + "_min"]
    ]
    if metrics["ece"] > gate["ece_max"]:
        failures.append(f"ece {metrics['ece']:.4f} is above {gate['ece_max']}")
    return failures


def main() -> None:
    config = load_config()
    predictor = Predictor()
    metadata = predictor.metadata
    train_path = PROCESSED / "train.parquet"
    if hashlib.sha256(train_path.read_bytes()).hexdigest() != metadata["data_sha256"]:
        sys.exit("the model was not trained on the current data: run `python -m ml.training.train`")
    test = pd.read_parquet(PROCESSED / "test.parquet")
    X = test[metadata["tags"]].to_numpy(dtype="int8")
    y = test["condition"].to_numpy(dtype=object).astype(str)
    source = test["source"].to_numpy(dtype=object).astype(str)
    model, classes = predictor.model, predictor.model.classes_.astype(str)
    full = model.predict_proba(X)
    short = model.predict_proba(keep_random_symptoms(X, 2, np.random.default_rng(config["seed"])))

    overall = score(full, short, classes, y, config["top_k"])
    by_source = {
        name: score(full[source == name], short[source == name], classes, y[source == name], config["top_k"])
        for name in sorted(set(source))
    }
    recall = recall_by_condition(full, classes, y, config["top_k"])
    recall_short = recall_by_condition(short, classes, y, config["top_k"])
    failures = gate_failures(overall, config["quality_gate"])

    cv = metadata["metrics"]["cv"]
    names = sorted(classes, key=lambda c: (recall_short[c], recall[c]))
    lines = [
        "# Final evaluation on the test set", "",
        f"Model `{metadata['model_version']}`, {len(test):,} held-out rows. "
        "No symptom pattern in this set appears in training.", "",
        "| Metric | Cross-validation | Test | Dataset rows | Generated rows |", "|---|---|---|---|---|",
    ]
    for key in overall:
        lines.append(
            f"| {key} | {cv[key]:.4f} " if key in cv else f"| {key} | - "
        )
        lines[-1] += (f"| {overall[key]:.4f} | {by_source['dataset'][key]:.4f} "
                      f"| {by_source['generated'][key]:.4f} |")
    lines += [
        "", f"**Quality gate:** {'passed' if not failures else 'FAILED: ' + '; '.join(failures)}.", "",
        "## Recall@3 by condition", "", "| Condition | All symptoms | 2 symptoms |", "|---|---|---|",
        *[f"| {c} | {recall[c]:.3f} | {recall_short[c]:.3f} |" for c in names], "",
        "These scores describe how well the model recovers patterns in this data. "
        "They are not evidence of medical accuracy.", "",
    ]
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "evaluation.md").write_text("\n".join(lines), encoding="utf-8")

    metadata["metrics"]["test"] = {k: round(v, 4) for k, v in overall.items()}
    metadata["metrics"]["test_by_source"] = {
        name: {k: round(v, 4) for k, v in values.items()} for name, values in by_source.items()
    }
    (MODEL_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print("\n".join(lines[4:4 + len(overall) + 4]))
    print("weakest:", {c: round(recall_short[c], 2) for c in names[:3]})
    if failures:
        sys.exit("quality gate failed")


if __name__ == "__main__":
    main()
