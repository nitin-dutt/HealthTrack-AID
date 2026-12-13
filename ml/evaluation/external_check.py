"""Outside check on patient-style sentences we did not write. Report only: never used to choose anything."""

import json
import sys

from app.model_store import Predictor
from app.services.semantic import SemanticMatcher, load_encoder
from app.services.tagging import extract
from ml.common import RAW, REPORTS

# Their label -> our condition. Labels without a clear match are left out.
LABELS = {
    "bronchial asthma": "asthma", "chicken pox": "chickenpox", "common cold": "common_cold",
    "dengue": "dengue", "diabetes": "type2_diabetes", "fungal infection": "fungal_skin",
    "gastroesophageal reflux disease": "gerd", "jaundice": "hepatitis_a", "malaria": "malaria",
    "migraine": "migraine", "typhoid": "typhoid", "urinary tract infection": "uti",
}


def measure(predictor, rows: list[tuple[str, str]], matcher=None) -> dict:
    results, counts = [], []
    for text, truth in rows:
        symptoms = set(extract(text)[0])
        if matcher:
            symptoms |= set(matcher.suggest(text, exclude=symptoms | set(extract(text)[1])))
        ranked = [c.id for c in predictor.predict(symptoms)] if symptoms else []
        counts.append(len(symptoms))
        results.append((truth, bool(symptoms), ranked[:1] == [truth], truth in ranked))

    def share(values):
        return sum(values) / len(values) if values else 0.0

    return {
        "summary": {
            "With at least one symptom recognised": f"{share([r[1] for r in results]):.1%}",
            "Symptoms recognised per sentence (mean)": f"{share(counts):.2f}",
            "Top-1, all sentences": f"{share([r[2] for r in results]):.1%}",
            "Top-3, all sentences (unrecognised counts as a miss)": f"{share([r[3] for r in results]):.1%}",
            "Top-3, recognised sentences only": f"{share([r[3] for r in results if r[1]]):.1%}",
        },
        "by_condition": {
            c: (len(v), share(v))
            for c in sorted(set(LABELS.values()))
            if (v := [r[3] for r in results if r[0] == c])
        },
    }


def main() -> None:
    predictor = Predictor()
    rows = []
    for path in sorted((RAW / "symptom_to_diagnosis").glob("*.jsonl")):
        rows += [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = [(r["input_text"], LABELS[r["output_text"]]) for r in rows if r["output_text"] in LABELS]

    base = measure(predictor, rows)
    with_hf = measure(predictor, rows, SemanticMatcher(load_encoder())) if "--semantic" in sys.argv else None
    header = ["| Measure | Alias list |", "|---|---|"]
    if with_hf:
        header = ["| Measure | Alias list | With Hugging Face matching |", "|---|---|---|"]
    extra = (lambda key: f" {with_hf['summary'][key]} |") if with_hf else (lambda key: "")
    lines = [
        "# Outside check", "",
        "Sentences from `gretelai/symptom_to_diagnosis` (Apache 2.0) for the "
        f"{len(LABELS)} conditions we share, {len(rows)} in all. We did not write them, and they may be "
        "machine-generated. Nothing was tuned on this data.",
        *(["", "The Hugging Face column assumes the patient accepts every guess."] if with_hf else []), "",
        *header, *[f"| {key} | {value} |{extra(key)}" for key, value in base["summary"].items()], "",
        "## Top-3 by condition (alias list)", "", "| Condition | Sentences | Top-3 |", "|---|---|---|",
        *[f"| {c} | {n} | {v:.0%} |" for c, (n, v) in sorted(base["by_condition"].items(), key=lambda i: i[1][1])],
        "",
        "The gap from the test set shows what limits real use: recognising everyday wording, "
        "and symptom patterns that differ from our training data.", "",
    ]
    (REPORTS / "external_check.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
