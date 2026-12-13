import hashlib

import numpy as np
import pandas as pd
import pytest

from ml.common import load_conditions, load_config, load_tags
from ml.preprocessing.clean import clean, read_column_map
from ml.preprocessing.download import verify
from ml.preprocessing.generate import build, generate_rows
from ml.preprocessing.split import split

CONFIG = {"seed": 1, "min_unique_rows": 2, "rows_per_condition": 40, "rows_per_generated": 40, "noise_rate": 0.0}
CONDITIONS = [
    {"id": "a", "dataset_labels": ["alpha", "alpha variant"]},
    {"id": "b", "dataset_labels": [], "profile": {"t1": 5, "t2": 3, "t3": 1}},
]


def raw_frame():
    return pd.DataFrame(
        {
            "diseases": ["Alpha ", "alpha variant", "alpha", "alpha", "other"],
            "x": [1, 0, 1, 0, 1],
            "x_again": [0, 1, 0, 0, 0],
            "y": [0, 0, 1, 0, 0],
        }
    )


def test_cleaning_maps_columns_then_removes_duplicates():
    data, report, generated = clean(raw_frame(), CONDITIONS, {"t1": ["x", "x_again"], "t2": ["y"]},
                                    ["t1", "t2", "t3"], CONFIG)
    # rows 0 and 1 differ in raw columns but become identical after mapping; row 3 has no symptom
    assert sorted(data[["t1", "t2"]].values.tolist()) == [[1, 0], [1, 1]]
    assert generated == ["b"]
    assert any("Remove duplicate" in line for line in report)


def test_generation_is_seeded_and_fills_missing_conditions():
    data, _, _ = clean(raw_frame(), CONDITIONS, {"t1": ["x", "x_again"], "t2": ["y"]},
                       ["t1", "t2", "t3"], CONFIG)
    first = build(data, CONDITIONS, ["t1", "t2", "t3"], CONFIG)
    assert first.equals(build(data, CONDITIONS, ["t1", "t2", "t3"], CONFIG))
    assert set(first.loc[first["condition"] == "b", "source"]) == {"generated"}


def test_split_never_shares_a_symptom_pattern():
    tags = ["t1", "t2", "t3", "t4"]
    rows = [{"condition": c, **{t: (n >> i) & 1 for i, t in enumerate(tags)}}
            for c in ("a", "b") for n in range(1, 16)]
    train, test = split(pd.DataFrame(rows), tags, folds=5, seed=1)
    assert len(test) > 0
    assert not set(train["group"]) & set(test["group"])


def test_mapping_files_are_consistent():
    tags = set(load_tags())
    assert set(read_column_map()) <= tags
    conditions = load_conditions()
    assert len({c["id"] for c in conditions}) == len(conditions) == 30
    for condition in conditions:
        assert set(condition.get("profile") or {}) <= tags, condition["id"]


def test_generation_fails_when_a_profile_cannot_make_enough_rows():
    data, _, _ = clean(raw_frame(), CONDITIONS, {"t1": ["x", "x_again"], "t2": ["y"]},
                       ["t1", "t2", "t3"], CONFIG)
    with pytest.raises(SystemExit, match="too few unique rows"):
        build(data, CONDITIONS, ["t1", "t2", "t3"], {**CONFIG, "min_unique_rows": 30})


def test_download_rejects_a_changed_file(tmp_path):
    path = tmp_path / "data.csv"
    path.write_bytes(b"abc")
    good = {"sha256": hashlib.sha256(b"abc").hexdigest()}
    blob = {"git_blob_sha1": hashlib.sha1(b"blob 3\0abc").hexdigest()}
    assert verify(path, good) and verify(path, blob)
    path.write_bytes(b"abd")
    assert not verify(path, good) and not verify(path, blob)


def test_signature_symptoms_survive_deduplication():
    tags, config = load_tags(), load_config()
    sizes = np.array([3, 4, 5, 5, 6, 7])
    for condition in load_conditions():
        if not condition.get("profile"):
            continue
        frame = generate_rows(condition, tags, sizes, config, np.random.default_rng(0))
        for tag, weight in condition["profile"].items():
            if weight >= 9:
                assert frame[tag].mean() >= 0.75, (condition["id"], tag, frame[tag].mean())
