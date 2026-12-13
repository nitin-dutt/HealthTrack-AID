# Threshold for Hugging Face matching

40 symptom phrases and 24 non-symptom sentences.

| Threshold | Correct | Wrong symptom | False match on non-symptom text | Precision |
|---|---|---|---|---|
| 0.40 | 28 of 35 | 6 | 4 | 0.74 |
| 0.45 | 28 of 35 | 5 | 2 | 0.80 |
| 0.50 | 28 of 35 | 4 | 2 | 0.82 |
| 0.55 | 27 of 35 | 3 | 1 | 0.87 |
| 0.60 | 25 of 35 | 3 | 0 | 0.89 |
| 0.65 | 20 of 35 | 3 | 0 | 0.87 |
| 0.70 | 13 of 35 | 2 | 0 | 0.87 |
| 0.75 | 9 of 35 | 0 | 0 | 1.00 |
| 0.80 | 3 of 35 | 0 | 0 | 1.00 |

**In use:** 0.6. It catches the most phrases without any false match on non-symptom text. Some guesses name the wrong symptom, which is tolerated because every guess is labelled and the patient checks it before it is used.
