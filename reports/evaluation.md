# Final evaluation on the test set

Model `naive_bayes-66b7a00e`, 1,990 held-out rows. No symptom pattern in this set appears in training.

| Metric | Cross-validation | Test | Dataset rows | Generated rows |
|---|---|---|---|---|
| top1_accuracy | - | 0.9357 | 0.9419 | 0.9250 |
| top3_accuracy | 0.9938 | 0.9935 | 0.9936 | 0.9932 |
| top3_two_symptoms | 0.8810 | 0.8759 | 0.9125 | 0.8131 |
| macro_f1 | 0.9328 | 0.9352 | 0.9515 | 0.9401 |
| ece | 0.0024 | 0.0074 | 0.0104 | 0.0140 |
| mrr | 0.9637 | 0.9637 | 0.9671 | 0.9578 |
| mrr_two_symptoms | 0.7749 | 0.7670 | 0.8105 | 0.6925 |
| log_loss_two_symptoms | 0.8699 | 0.9182 | 0.6605 | 1.3600 |

**Quality gate:** passed.

## Recall@3 by condition

| Condition | All symptoms | 2 symptoms |
|---|---|---|
| malaria | 0.980 | 0.388 |
| chikungunya | 1.000 | 0.680 |
| typhoid | 1.000 | 0.680 |
| common_cold | 0.960 | 0.720 |
| chickenpox | 1.000 | 0.720 |
| tonsillitis | 1.000 | 0.735 |
| flu | 0.990 | 0.740 |
| allergic_rhinitis | 0.990 | 0.770 |
| food_poisoning | 1.000 | 0.780 |
| hepatitis_a | 1.000 | 0.800 |
| viral_fever | 0.940 | 0.820 |
| dengue | 0.980 | 0.880 |
| asthma | 0.990 | 0.890 |
| conjunctivitis | 0.990 | 0.890 |
| migraine | 1.000 | 0.900 |
| vertigo | 1.000 | 0.936 |
| tuberculosis | 1.000 | 0.940 |
| uti | 1.000 | 0.940 |
| gastroenteritis | 1.000 | 0.960 |
| type2_diabetes | 1.000 | 0.980 |
| sinusitis | 1.000 | 0.990 |
| anaemia | 1.000 | 1.000 |
| ear_infection | 1.000 | 1.000 |
| fungal_skin | 1.000 | 1.000 |
| gerd | 1.000 | 1.000 |
| hypothyroidism | 1.000 | 1.000 |
| osteoarthritis | 1.000 | 1.000 |
| period_pain | 1.000 | 1.000 |
| scabies | 1.000 | 1.000 |
| sprain_strain | 1.000 | 1.000 |

These scores describe how well the model recovers patterns in this data. They are not evidence of medical accuracy.
