"""Hold out a test set in which no symptom pattern also appears in training."""

import hashlib

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from ml.common import INTERIM, PROCESSED, load_config, load_tags


def split(data: pd.DataFrame, tags: list[str], folds: int, seed: int):
    data = data.copy()
    data["group"] = [hashlib.sha1(row.tobytes()).hexdigest() for row in data[tags].to_numpy(dtype="int8")]
    splitter = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed)
    train_index, test_index = next(splitter.split(data[tags], data["condition"], data["group"]))
    train, test = data.iloc[train_index], data.iloc[test_index]
    if set(train["group"]) & set(test["group"]):
        raise RuntimeError("leak: a symptom pattern is in both train and test")
    return train.reset_index(drop=True), test.reset_index(drop=True)


def main() -> None:
    config = load_config()
    data = pd.read_parquet(INTERIM / "combined.parquet")
    train, test = split(data, load_tags(), config["test_folds"], config["seed"])
    PROCESSED.mkdir(parents=True, exist_ok=True)
    train.to_parquet(PROCESSED / "train.parquet", index=False)
    test.to_parquet(PROCESSED / "test.parquet", index=False)
    print(f"train {len(train):,}  test {len(test):,}  shared patterns 0")


if __name__ == "__main__":
    main()
