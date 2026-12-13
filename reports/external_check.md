# Outside check

Sentences from `gretelai/symptom_to_diagnosis` (Apache 2.0) for the 12 conditions we share, 573 in all. We did not write them, and they may be machine-generated. Nothing was tuned on this data.

The Hugging Face column assumes the patient accepts every guess.

| Measure | Alias list | With Hugging Face matching |
|---|---|---|
| With at least one symptom recognised | 89.4% | 99.5% |
| Symptoms recognised per sentence (mean) | 2.69 | 4.16 |
| Top-1, all sentences | 31.8% | 47.1% |
| Top-3, all sentences (unrecognised counts as a miss) | 52.0% | 74.3% |
| Top-3, recognised sentences only | 58.2% | 74.7% |

## Top-3 by condition (alias list)

| Condition | Sentences | Top-3 |
|---|---|---|
| common_cold | 49 | 6% |
| asthma | 50 | 12% |
| uti | 48 | 15% |
| type2_diabetes | 50 | 20% |
| gerd | 49 | 41% |
| hepatitis_a | 40 | 55% |
| typhoid | 47 | 57% |
| dengue | 50 | 62% |
| migraine | 42 | 79% |
| chickenpox | 50 | 88% |
| malaria | 50 | 94% |
| fungal_skin | 48 | 100% |

The gap from the test set shows what limits real use: recognising everyday wording, and symptom patterns that differ from our training data.
