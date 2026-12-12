# Cleaning report

Source revision `5f2080be444ba0f43c48b923ffc62d3e3b4897f5`.

| Step                                             | Rows |
|---|---|
| Raw rows | 246,945 |
| Keep target conditions, merge source labels | 19,032 |
| Map 377 symptom columns to 103 tags (logical OR) | 19,032 |
| Drop rows with no mapped symptom | 19,032 |
| Remove duplicate (condition, symptoms) rows | 9,448 |
| Keep conditions with >= 150 unique rows | 9,197 |
| Cap at 500 rows per condition | 6,289 |

Rows whose symptom pattern also appears under another condition (before the cap): 450.

## Unique rows per condition

| Condition | Unique rows | Source |
|---|---|---|
| common_cold | 635 | dataset |
| flu | 521 | dataset |
| asthma | 604 | dataset |
| allergic_rhinitis | 591 | dataset |
| gastroenteritis | 857 | dataset |
| gerd | 185 | dataset |
| uti | 815 | dataset |
| anaemia | 285 | dataset |
| migraine | 50 | generated |
| conjunctivitis | 1,938 | dataset |
| fungal_skin | 199 | dataset |
| scabies | 52 | generated |
| sinusitis | 487 | dataset |
| tonsillitis | 90 | generated |
| ear_infection | 429 | dataset |
| osteoarthritis | 796 | dataset |
| sprain_strain | 651 | dataset |
| period_pain | 204 | dataset |
| viral_fever | 0 | generated |
| dengue | 0 | generated |
| malaria | 0 | generated |
| typhoid | 0 | generated |
| chikungunya | 0 | generated |
| tuberculosis | 0 | generated |
| food_poisoning | 0 | generated |
| hepatitis_a | 0 | generated |
| type2_diabetes | 0 | generated |
| vertigo | 0 | generated |
| chickenpox | 26 | generated |
| hypothyroidism | 33 | generated |
