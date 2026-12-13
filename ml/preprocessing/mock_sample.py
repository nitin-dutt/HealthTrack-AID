"""A small, readable sample of the training data: one typical row for each condition.

It is for people to read. The model trains on the full training split, not on this file.
"""

import pandas as pd

from ml.common import DATA, MAPPINGS, PROCESSED, load_conditions, load_tags, load_yaml

SAMPLE = DATA / "mock" / "sample.csv"
MIN_SYMPTOMS, MAX_SYMPTOMS = 3, 6


def typical_rows(train: pd.DataFrame, tags: list[str], labels: dict, conditions: dict) -> pd.DataFrame:
    """For each condition, a row with up to six symptoms, picking the ones most common for it."""
    rows = []
    for condition_id, name in conditions.items():
        group = train[train["condition"] == condition_id]
        matrix = group[tags].to_numpy(dtype=float)
        count = matrix.sum(axis=1)
        sized = (count >= MIN_SYMPTOMS) & (count <= MAX_SYMPTOMS)
        score = matrix @ matrix.mean(axis=0) / count.clip(min=1)
        best = max(range(len(group)), key=lambda i: (sized[i], count[i], score[i], -i))
        rows.append({
            "condition": name,
            "symptoms": ", ".join(labels[tag] for tag, present in zip(tags, matrix[best], strict=True) if present),
            "source": group["source"].iloc[best],
        })
    return pd.DataFrame(rows)


def main() -> None:
    tags = load_tags()
    labels = {entry["tag"]: entry["label"] for entry in load_yaml(MAPPINGS / "symptoms.yaml")}
    conditions = {c["id"]: c["label"] for c in load_conditions()}
    sample = typical_rows(pd.read_parquet(PROCESSED / "train.parquet"), tags, labels, conditions)
    SAMPLE.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(SAMPLE, index=False, lineterminator="\n")
    print(sample.to_string(index=False))


if __name__ == "__main__":
    main()
