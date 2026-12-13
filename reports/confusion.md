# Confusion analysis

Out-of-fold predictions from 5-fold grouped cross-validation on 7,959 training rows. The test split is not used.

## All symptoms

Ranked first correctly: 93.5%.

![Confusion matrix, all symptoms](../docs/images/confusion-all-symptoms.svg)

| True condition | Ranked first instead | Share of its rows |
|---|---|---|
| Scabies | Fungal skin infection | 15% |
| Food poisoning | Gastroenteritis | 14% |
| Fungal skin infection | Scabies | 12% |
| Common cold | Ear infection | 9% |
| Common cold | Sinusitis | 7% |
| Typhoid | Malaria | 6% |
| Tonsillitis | Sinusitis | 6% |
| Viral fever | Typhoid | 6% |

## Two symptoms

Ranked first correctly: 64.6%.

![Confusion matrix, two symptoms](../docs/images/confusion-two-symptoms.svg)

| True condition | Ranked first instead | Share of its rows |
|---|---|---|
| Scabies | Fungal skin infection | 46% |
| Common cold | Ear infection | 30% |
| Osteoarthritis | Sprain or strain | 28% |
| Food poisoning | Gastroenteritis | 28% |
| Common cold | Sinusitis | 25% |
| Allergic rhinitis (hay fever) | Sinusitis | 24% |
| Tonsillitis | Sinusitis | 22% |
| Ear infection | Sinusitis | 21% |
