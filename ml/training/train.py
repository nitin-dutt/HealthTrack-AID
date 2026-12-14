"""Compare models by grouped cross-validation on the training split, calibrate the winner, save it.

The test split is never read here.
"""

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from importlib.metadata import version

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, log_loss
from sklearn.model_selection import ParameterGrid, StratifiedGroupKFold
from sklearn.naive_bayes import BernoulliNB

from ml.common import PROCESSED, REPORTS, ROOT, load_conditions, load_config, load_tags

MODELS = ROOT / "models"


def candidates(seed: int) -> list[tuple[str, object, dict]]:
    """Listed from simplest to most complex; ties go to the earlier one."""
    return [
        ("baseline", DummyClassifier(strategy="prior"), {}),
        ("naive_bayes", BernoulliNB(), {"alpha": [0.1, 0.5, 1.0]}),
        ("logistic_regression", LogisticRegression(max_iter=3000), {"C": [0.3, 1.0, 3.0]}),
        ("random_forest", RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1),
         {"min_samples_leaf": [1, 3]}),
    ]


def grouped_splits(X, y, groups, folds: int, seed: int) -> list:
    return list(StratifiedGroupKFold(folds, shuffle=True, random_state=seed).split(X, y, groups))


def calibration_error(probabilities: np.ndarray, correct: np.ndarray, bins: int = 10) -> float:
    """Expected calibration error of the top score: |accuracy - confidence| averaged over bins."""
    confidence = probabilities.max(axis=1)
    index = np.minimum((confidence * bins).astype(int), bins - 1)
    error = 0.0
    for b in range(bins):
        inside = index == b
        if inside.any():
            error += inside.mean() * abs(correct[inside].mean() - confidence[inside].mean())
    return float(error)


def keep_random_symptoms(X: np.ndarray, k: int, rng) -> np.ndarray:
    """Imitate a patient who mentions only k of their symptoms."""
    partial = np.zeros_like(X)
    for row, symptoms in enumerate(X):
        present = np.flatnonzero(symptoms)
        partial[row, rng.choice(present, size=min(k, len(present)), replace=False)] = 1
    return partial


def mean_reciprocal_rank(probabilities: np.ndarray, classes: np.ndarray, y: np.ndarray) -> float:
    """Average of 1 / position of the true condition (1st = 1, 2nd = 0.5, 3rd = 0.33)."""
    ranked = classes[np.argsort(-probabilities, axis=1, kind="stable")]
    positions = (ranked == y[:, None]).argmax(axis=1) + 1
    return float((1 / positions).mean())


def recall_by_condition(probabilities: np.ndarray, classes: np.ndarray, y: np.ndarray, k: int) -> dict[str, float]:
    """For each condition, the share of its rows where it is among the top k."""
    top = classes[np.argsort(-probabilities, axis=1, kind="stable")[:, :k]]
    hit = (top == y[:, None]).any(axis=1)
    return {str(c): float(hit[y == c].mean()) for c in classes}


def cross_validate(estimator, X, y, groups, splits, method: str | None, config: dict):
    """Out-of-fold scores. Calibration, when used, is fitted inside each training fold."""
    classes = np.unique(y)
    probabilities = np.zeros((len(y), len(classes)))
    short_input = np.zeros_like(probabilities)
    rng = np.random.default_rng(config["seed"])
    for train, held_out in splits:
        model = estimator
        if method:
            inner = grouped_splits(X[train], y[train], groups[train], config["cv_folds"], config["seed"])
            model = CalibratedClassifierCV(estimator, method=method, cv=inner, ensemble=False)
        model.fit(X[train], y[train])
        probabilities[held_out] = model.predict_proba(X[held_out])
        short_input[held_out] = model.predict_proba(keep_random_symptoms(X[held_out], 2, rng))
    predicted = classes[probabilities.argmax(axis=1)]
    top_k = classes[np.argsort(probabilities, axis=1)[:, -config["top_k"]:]]
    metrics = {
        "top3_accuracy": float((top_k == y[:, None]).any(axis=1).mean()),
        "top3_two_symptoms": float(
            (classes[np.argsort(short_input, axis=1)[:, -config["top_k"]:]] == y[:, None]).any(axis=1).mean()
        ),
        "log_loss_two_symptoms": float(log_loss(y, short_input, labels=classes)),
        "macro_f1": float(f1_score(y, predicted, average="macro", zero_division=0)),
        "ece": calibration_error(probabilities, predicted == y),
        "mrr": mean_reciprocal_rank(probabilities, classes, y),
        "mrr_two_symptoms": mean_reciprocal_rank(short_input, classes, y),
    }
    return metrics, probabilities, short_input


def select(results: list[dict], tolerance: float, ece_tolerance: float) -> dict:
    """Best top-3 with two symptoms, then full top-3, macro F1, calibration error, then the simplest."""
    pool = results
    for key, sign, margin in (("top3_two_symptoms", 1, tolerance), ("top3_accuracy", 1, tolerance), ("macro_f1", 1, tolerance), ("ece", -1, ece_tolerance)):
        best = max(sign * r[key] for r in pool)
        pool = [r for r in pool if best - sign * r[key] <= margin]
    return min(pool, key=lambda r: r["order"])


def log_runs(results: list[dict]) -> None:
    import mlflow

    mlflow.set_tracking_uri(f"sqlite:///{(ROOT / 'mlflow.db').as_posix()}")
    mlflow.set_experiment("healthtrack-model-selection")
    for r in results:
        with mlflow.start_run(run_name=f"{r['name']}-{r['calibration'] or 'raw'}"):
            mlflow.log_params({"model": r["name"], "calibration": r["calibration"] or "none", **r["params"]})
            mlflow.log_metrics({k: r[k] for k in ("top3_accuracy", "top3_two_symptoms", "log_loss_two_symptoms", "macro_f1", "ece")})


def main() -> None:
    config, tags = load_config(), load_tags()
    train = pd.read_parquet(PROCESSED / "train.parquet")
    X = train[tags].to_numpy(dtype="int8")
    y = train["condition"].to_numpy(dtype=object).astype(str)
    groups = train["group"].to_numpy(dtype=object).astype(str)
    splits = grouped_splits(X, y, groups, config["cv_folds"], config["seed"])

    results, best_per_model = [], []
    for order, (name, estimator, grid) in enumerate(candidates(config["seed"])):
        tried = []
        for params in ParameterGrid(grid):
            metrics, _, _ = cross_validate(estimator.set_params(**params), X, y, groups, splits, None, config)
            tried.append({"name": name, "order": order, "params": params, "calibration": None, **metrics})
            print(name, params, {k: round(v, 4) for k, v in metrics.items()})
        results += tried
        best_per_model.append(max(tried, key=lambda r: (r["top3_two_symptoms"], r["top3_accuracy"], -r["ece"])))

    winner = select(best_per_model, config["tie_tolerance"], config["calibration_tie_tolerance"])
    _, estimator, _ = candidates(config["seed"])[winner["order"]]
    estimator.set_params(**winner["params"])

    variants, out_of_fold, out_of_fold_short = [], {}, {}
    for order, method in enumerate((None, "sigmoid", "isotonic")):
        metrics, probabilities, short_input = cross_validate(estimator, X, y, groups, splits, method, config)
        variants.append({"name": winner["name"], "order": order, "params": winner["params"],
                         "calibration": method, **metrics})
        out_of_fold[method] = probabilities
        out_of_fold_short[method] = short_input
        print("calibration", method, {k: round(v, 4) for k, v in metrics.items()})
    best_top3 = max(v["top3_accuracy"] for v in variants)
    final = min((v for v in variants if best_top3 - v["top3_accuracy"] <= config["tie_tolerance"]),
                key=lambda v: v["ece"])

    model = estimator
    if final["calibration"]:
        model = CalibratedClassifierCV(estimator, method=final["calibration"], cv=splits, ensemble=False)
    model.fit(X, y)

    classes = np.unique(y)
    chosen, chosen_short = out_of_fold[final["calibration"]], out_of_fold_short[final["calibration"]]
    recall = {
        "recall_at_1": recall_by_condition(chosen, classes, y, 1),
        "recall_at_3": recall_by_condition(chosen, classes, y, config["top_k"]),
        "recall_at_3_two_symptoms": recall_by_condition(chosen_short, classes, y, config["top_k"]),
    }

    MODELS.mkdir(exist_ok=True)
    joblib.dump(model, MODELS / "model.joblib", compress=3)
    model_sha = hashlib.sha256((MODELS / "model.joblib").read_bytes()).hexdigest()
    share = train.groupby("condition")[tags].mean()
    metadata = {
        "model_version": f"{final['name']}-{model_sha[:8]}",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_commit": subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                                     capture_output=True, text=True).stdout.strip(),
        "algorithm": final["name"],
        "params": final["params"],
        "calibration": final["calibration"],
        "tags": tags,
        "conditions": {c["id"]: c["label"] for c in load_conditions()},
        "condition_symptoms": {
            c: {t: round(float(share.loc[c, t]), 2) for t in tags if share.loc[c, t] >= 0.2} for c in share.index
        },
        "low_confidence_threshold": round(float(np.quantile(out_of_fold[final["calibration"]].max(axis=1), 0.10)), 3),
        "data_sha256": hashlib.sha256((PROCESSED / "train.parquet").read_bytes()).hexdigest(),
        "model_sha256": model_sha,
        "config": config,
        "library_versions": {p: version(p) for p in ("scikit-learn", "numpy", "joblib")},
        "metrics": {
            "cv": {k: round(v, 4) for k, v in final.items() if isinstance(v, float)},
            "cv_by_condition": {name: {c: round(v, 4) for c, v in values.items()} for name, values in recall.items()},
        },
    }
    (MODELS / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    def row(r):
        params = ", ".join(f"{k}={v}" for k, v in r["params"].items()) or "-"
        return (f"| {r['name']} | {params} | {r['calibration'] or 'none'} | {r['top3_accuracy']:.4f} "
                f"| {r['top3_two_symptoms']:.4f} | {r['log_loss_two_symptoms']:.2f} "
                f"| {r['macro_f1']:.4f} | {r['ece']:.4f} | {r['mrr']:.4f} | {r['mrr_two_symptoms']:.4f} |")

    header = [
        "| Model | Settings | Calibration | Top-3 | Top-3, 2 symptoms | Log loss, 2 symptoms | Macro F1 | Calibration error | MRR | MRR, 2 symptoms |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    text = "\n".join([
        "# Model selection", "",
        f"{config['cv_folds']}-fold grouped, stratified cross-validation on {len(train):,} training rows. "
        "The test split is not used here.", "",
        "## Candidates", "", *header, *map(row, results), "",
        f"## Calibration of the selected model ({winner['name']})", "", *header, *map(row, variants), "",
        f"**Selected:** {final['name']}, calibration {final['calibration'] or 'none'}.", "",
        "Rule: highest top-3 accuracy when only two symptoms are given, then full top-3, macro F1, "
        f"calibration error, then the simpler model. Differences within {config['tie_tolerance']} count as equal.", "",
    ])
    names = sorted(classes, key=lambda c: (recall["recall_at_3_two_symptoms"][c], recall["recall_at_1"][c]))
    weakest = ", ".join(f"{c} ({recall['recall_at_3_two_symptoms'][c]:.2f})" for c in names[:3])
    text += "\n".join([
        "", "## Recall by condition (selected model)", "",
        f"Weakest with only two symptoms: {weakest}.", "",
        "| Condition | Recall@1 | Recall@3 | Recall@3, 2 symptoms |", "|---|---|---|---|",
        *[f"| {c} | {recall['recall_at_1'][c]:.3f} | {recall['recall_at_3'][c]:.3f} "
          f"| {recall['recall_at_3_two_symptoms'][c]:.3f} |" for c in names], "",
    ])
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "model_selection.md").write_text(text, encoding="utf-8")
    log_runs(results + variants)
    print(f"selected {metadata['model_version']} calibration={final['calibration']} "
          f"size={(MODELS / 'model.joblib').stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
