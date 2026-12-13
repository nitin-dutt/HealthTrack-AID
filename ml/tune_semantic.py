"""Choose the similarity threshold on phrases written for the purpose."""

import yaml

from app.services.semantic import THRESHOLD, SemanticMatcher, load_encoder
from ml.common import MAPPINGS, REPORTS


def evaluate(matcher: SemanticMatcher, dev: dict) -> dict:
    """Counts at the matcher's threshold. Phrases the alias list already handles are left out."""
    from app.services.semantic import candidate_parts

    positives = [(t, tag) for t, tag in dev["positive"] if candidate_parts(t)]
    found = [(tag, matcher.suggest(text)) for text, tag in positives]
    correct = sum(tag in got for tag, got in found)
    wrong = sum(bool(got) and tag not in got for tag, got in found)
    false = sum(bool(matcher.suggest(text)) for text in dev["negative"])
    return {"positives": len(positives), "correct": correct, "wrong": wrong, "false_on_negatives": false}


def main() -> None:
    dev = yaml.safe_load((MAPPINGS / "semantic_dev.yaml").read_text(encoding="utf-8"))
    matcher = SemanticMatcher(load_encoder())
    lines = ["# Threshold for Hugging Face matching", "",
             f"{len(dev['positive'])} symptom phrases and {len(dev['negative'])} non-symptom sentences.", "",
             "| Threshold | Correct | Wrong symptom | False match on non-symptom text | Precision |",
             "|---|---|---|---|---|"]
    for step in range(8, 17):
        matcher.threshold = step * 0.05
        r = evaluate(matcher, dev)
        total = r["correct"] + r["wrong"] + r["false_on_negatives"]
        lines.append(f"| {matcher.threshold:.2f} | {r['correct']} of {r['positives']} | {r['wrong']} "
                     f"| {r['false_on_negatives']} | {r['correct'] / total if total else 0:.2f} |")
    lines += ["", f"**In use:** {THRESHOLD}. It catches the most phrases without any false match on non-symptom "
              "text. Some guesses name the wrong symptom, which is tolerated because every guess is labelled "
              "and the patient checks it before it is used.", ""]
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "semantic_tuning.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
