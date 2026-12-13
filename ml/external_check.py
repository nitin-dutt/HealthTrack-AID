"""Outside check on patient-style sentences we did not write. Report only: never used to choose anything."""

import json

from app.model_store import Predictor
from app.services.tagging import extract
from ml.common import RAW, REPORTS

# Their label -> our condition. Labels without a clear match are left out.
LABELS = {
    "bronchial asthma": "asthma", "chicken pox": "chickenpox", "common cold": "common_cold",
    "dengue": "dengue", "diabetes": "type2_diabetes", "fungal infection": "fungal_skin",
    "gastroesophageal reflux disease": "gerd", "jaundice": "hepatitis_a", "malaria": "malaria",
    "migraine": "migraine", "typhoid": "typhoid", "urinary tract infection": "uti",
}


def main() -> None:
    predictor = Predictor()
    rows = []
    for path in sorted((RAW / "symptom_to_diagnosis").glob("*.jsonl")):
        rows += [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = [(r["input_text"], LABELS[r["output_text"]]) for r in rows if r["output_text"] in LABELS]

    results, counts = [], []
    for text, truth in rows:
        symptoms = set(extract(text)[0])
        ranked = [c.id for c in predictor.predict(symptoms)] if symptoms else []
        counts.append(len(symptoms))
        results.append((truth, bool(symptoms), ranked[:1] == [truth], truth in ranked))

    matched = [r for r in results if r[1]]
    by_condition = {c: [r[3] for r in results if r[0] == c] for c in sorted(set(LABELS.values()))}
    def share(values):
        return sum(values) / len(values) if values else 0.0

    lines = [
        "# Outside check", "",
        "Sentences from `gretelai/symptom_to_diagnosis` (Apache 2.0) for the "
        f"{len(LABELS)} conditions we share. We did not write them, and they may be machine-generated. "
        "Nothing was tuned on this data.", "",
        "| Measure | Value |", "|---|---|",
        f"| Sentences | {len(results)} |",
        f"| With at least one symptom recognised | {share([r[1] for r in results]):.1%} |",
        f"| Symptoms recognised per sentence (mean) | {share(counts):.2f} |",
        f"| Top-1, all sentences | {share([r[2] for r in results]):.1%} |",
        f"| Top-3, all sentences (unrecognised counts as a miss) | {share([r[3] for r in results]):.1%} |",
        f"| Top-3, recognised sentences only | {share([r[3] for r in matched]):.1%} |",
        "", "| Condition | Sentences | Top-3 |", "|---|---|---|",
        *[f"| {c} | {len(v)} | {share(v):.0%} |" for c, v in sorted(by_condition.items(), key=lambda i: share(i[1]))],
        "",
        "The gap from the test set shows what limits real use: recognising everyday wording, "
        "and symptom patterns that differ from our training data.", "",
    ]
    (REPORTS / "external_check.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
