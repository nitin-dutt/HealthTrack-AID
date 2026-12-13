"""Describe the training data. The test split is deliberately never read here."""

import pandas as pd

from ml.common import PROCESSED, REPORTS, load_tags


def _table(header: list[str], rows: list[list]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return lines + ["| " + " | ".join(str(value) for value in row) + " |" for row in rows]


def describe(train: pd.DataFrame, tags: list[str], top: int = 5) -> str:
    per_row = train[tags].sum(axis=1)
    by_condition = train.groupby("condition")
    share = by_condition[tags].mean()
    sizes = by_condition.size().sort_values(ascending=False)

    lines = [
        "# Exploratory analysis (training data only)",
        "",
        f"{len(train):,} rows, {train['condition'].nunique()} conditions, {len(tags)} symptom tags.",
        "",
        "## Symptoms per row, by source",
        "",
        *_table(
            ["Source", "Rows", "Mean", "10th percentile", "90th percentile"],
            [
                [source, f"{len(values):,}", f"{values.mean():.2f}", int(values.quantile(0.1)), int(values.quantile(0.9))]
                for source, values in per_row.groupby(train["source"])
            ],
        ),
        "",
        "## Class balance",
        "",
        f"Largest to smallest class: {sizes.iloc[0]} to {sizes.iloc[-1]} rows ({sizes.iloc[0] / sizes.iloc[-1]:.1f}x).",
        "",
        "## Each condition: rows, source and most frequent symptoms",
        "",
        *_table(
            ["Condition", "Rows", "Source", "Most frequent symptoms"],
            [
                [
                    name,
                    count,
                    by_condition.get_group(name)["source"].iloc[0],
                    ", ".join(f"{tag} {value:.0%}" for tag, value in share.loc[name].nlargest(top).items()),
                ]
                for name, count in sizes.items()
            ],
        ),
        "",
        "## Most common symptoms overall",
        "",
        *_table(
            ["Symptom", "Share of rows"],
            [[tag, f"{value:.1%}"] for tag, value in train[tags].mean().nlargest(15).items()],
        ),
        "",
        "## Symptoms seen mostly in one source",
        "",
    ]
    by_source = train.groupby("source")[tags].mean()
    if len(by_source) > 1:
        for source in by_source.index:
            others = by_source.drop(index=source).max()
            only = sorted(tag for tag in tags if by_source.loc[source, tag] > 0.02 and others[tag] < 0.005)
            lines.append(f"- Mostly {source}: {', '.join(only) or 'none'}")
    lines += [
        "",
        "A model could use these to tell the sources apart, so metrics are reported separately by source.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    text = describe(pd.read_parquet(PROCESSED / "train.parquet"), load_tags())
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "eda.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
