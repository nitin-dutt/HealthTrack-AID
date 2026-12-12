"""Create rows for thin or missing conditions, then apply the same noise to every row."""

import sys

import numpy as np
import pandas as pd

from ml.common import INTERIM, REPORTS, load_conditions, load_config, load_tags


def generate_rows(condition: dict, tags: list[str], sizes: np.ndarray, config: dict, rng) -> pd.DataFrame:
    """Sample unique symptom sets from a profile, with symptom counts drawn from the dataset."""
    profile = condition.get("profile")
    if not profile:
        sys.exit(f"condition '{condition['id']}' needs a symptom profile in conditions.yaml")
    names = list(profile)
    weights = np.array([profile[n] for n in names], dtype=float)
    weights /= weights.sum()
    seen: set[tuple[str, ...]] = set()
    for _ in range(config["rows_per_condition"] * 20):
        size = min(int(rng.choice(sizes)), len(names))
        picked = tuple(sorted(rng.choice(names, size=size, replace=False, p=weights)))
        seen.add(picked)
        if len(seen) >= config["rows_per_condition"]:
            break
    frame = pd.DataFrame([{t: int(t in combo) for t in tags} for combo in sorted(seen)], dtype="int8")
    frame.insert(0, "condition", condition["id"])
    frame["source"] = "generated"
    return frame


def add_noise(data: pd.DataFrame, tags: list[str], rate: float, rng) -> pd.DataFrame:
    matrix = data[tags].to_numpy(copy=True)
    for row in np.flatnonzero(rng.random(len(matrix)) < rate):
        matrix[row, rng.integers(len(tags))] = 1
    noisy = data.copy()
    noisy[tags] = matrix
    return noisy


def build(cleaned: pd.DataFrame, conditions: list[dict], tags: list[str], config: dict) -> pd.DataFrame:
    rng = np.random.default_rng(config["seed"])
    present = set(cleaned["condition"])
    sizes = cleaned[tags].sum(axis=1).to_numpy()
    frames = [cleaned] + [
        generate_rows(c, tags, sizes, config, rng) for c in conditions if c["id"] not in present
    ]
    data = pd.concat(frames, ignore_index=True)
    data = add_noise(data, tags, config["noise_rate"], rng)
    data = data.drop_duplicates(subset=["condition", *tags]).reset_index(drop=True)
    counts = data["condition"].value_counts()
    small = {c["id"]: int(counts.get(c["id"], 0)) for c in conditions}
    small = {name: n for name, n in small.items() if n < config["min_unique_rows"]}
    if small:
        sys.exit(f"too few unique rows, widen these symptom profiles: {small}")
    return data


def main() -> None:
    cleaned = pd.read_parquet(INTERIM / "cleaned.parquet")
    data = build(cleaned, load_conditions(), load_tags(), load_config())
    data.to_parquet(INTERIM / "combined.parquet", index=False)
    summary = data.groupby(["condition", "source"]).size()
    text = "\n".join(
        ["# Combined data", "", "| Condition | Source | Rows |", "|---|---|---|"]
        + [f"| {c} | {s} | {n} |" for (c, s), n in summary.items()]
    )
    (REPORTS / "combined.md").write_text(text + "\n", encoding="utf-8")
    print(f"{len(data):,} rows, {data['condition'].nunique()} conditions")


if __name__ == "__main__":
    main()
