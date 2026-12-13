"""Raw dataset -> one deduplicated row per (condition, symptom pattern). Raw data is never edited."""

import csv
import sys

import pandas as pd

from ml.common import INTERIM, MAPPINGS, RAW, REPORTS, load_conditions, load_config, load_tags
from ml.preprocessing.download import load_sources, verify


def read_column_map() -> dict[str, list[str]]:
    """tag -> source columns that mean the same thing."""
    mapping: dict[str, list[str]] = {}
    with (MAPPINGS / "columns_to_tags.csv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["action"] == "map":
                mapping.setdefault(row["tag"], []).append(row["source_column"])
    return mapping


def clean(raw: pd.DataFrame, conditions: list[dict], column_map: dict, tags: list[str], config: dict):
    """Return (cleaned rows, report lines, ids of conditions that must be generated)."""
    report = [f"| {'Step':<48} | Rows |", "|---|---|", f"| Raw rows | {len(raw):,} |"]

    raw = raw.rename(columns=str.strip)
    labels = {label.lower(): c["id"] for c in conditions for label in c.get("dataset_labels", [])}
    condition = raw["diseases"].str.strip().str.lower().map(labels)
    raw, condition = raw[condition.notna()], condition[condition.notna()]
    report.append(f"| Keep target conditions, merge source labels | {len(raw):,} |")

    none = pd.Series(0, index=raw.index)
    merged = {
        tag: (raw[column_map[tag]].max(axis=1) if tag in column_map else none).astype("int8")
        for tag in tags
    }
    data = pd.DataFrame({"condition": condition, **merged}, index=raw.index)
    report.append(f"| Map {raw.shape[1] - 1} symptom columns to {len(tags)} tags (logical OR) | {len(data):,} |")

    data = data[data[tags].sum(axis=1) > 0]
    report.append(f"| Drop rows with no mapped symptom | {len(data):,} |")

    data = data.drop_duplicates(subset=["condition", *tags])
    report.append(f"| Remove duplicate (condition, symptoms) rows | {len(data):,} |")

    ambiguous = int(data.duplicated(subset=tags, keep=False).sum())
    counts = data["condition"].value_counts()
    usable = [c["id"] for c in conditions if counts.get(c["id"], 0) >= config["min_unique_rows"]]
    generated = [c["id"] for c in conditions if c["id"] not in usable]
    missing = [c["id"] for c in conditions if c["id"] in generated and not c.get("profile")]
    if missing:
        sys.exit(f"too few rows and no symptom profile for: {', '.join(missing)}")
    data = data[data["condition"].isin(usable)]
    report.append(f"| Keep conditions with >= {config['min_unique_rows']} unique rows | {len(data):,} |")

    data = (
        data.sample(frac=1, random_state=config["seed"])
        .groupby("condition", sort=False)
        .head(config["rows_per_condition"])
        .sort_values("condition", kind="stable")
        .reset_index(drop=True)
    )
    data["source"] = "dataset"
    report.append(f"| Cap at {config['rows_per_condition']} rows per condition | {len(data):,} |")

    report += [
        "",
        f"Rows whose symptom pattern also appears under another condition (before the cap): {ambiguous:,}.",
        "",
        "## Unique rows per condition",
        "",
        "| Condition | Unique rows | Source |",
        "|---|---|---|",
        *[
            f"| {c['id']} | {counts.get(c['id'], 0):,} | {'dataset' if c['id'] in usable else 'generated'} |"
            for c in conditions
        ],
    ]
    return data, report, generated


def main() -> None:
    source = next(s for s in load_sources() if s["path"].startswith("extensive/"))
    path = RAW / source["path"]
    if not path.exists() or not verify(path, source):
        sys.exit("raw file missing or changed: run `python -m ml.preprocessing.download`")
    data, report, generated = clean(
        pd.read_csv(path), load_conditions(), read_column_map(), load_tags(), load_config()
    )
    INTERIM.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    data.to_parquet(INTERIM / "cleaned.parquet", index=False)
    text = "\n".join(["# Cleaning report", "", f"Source revision `{source['revision']}`.", "", *report, ""])
    (REPORTS / "cleaning.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
