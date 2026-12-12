# Model selection

5-fold grouped, stratified cross-validation on 7,959 training rows. The test split is not used here.

## Candidates

| Model | Settings | Calibration | Top-3 | Top-3, 2 symptoms | Log loss, 2 symptoms | Macro F1 | Calibration error | MRR | MRR, 2 symptoms |
|---|---|---|---|---|---|---|---|---|---|
| baseline | - | none | 0.1508 | 0.1508 | 3.33 | 0.0032 | 0.0000 | 0.1747 | 0.1747 |
| naive_bayes | alpha=0.1 | none | 0.9938 | 0.8810 | 0.87 | 0.9328 | 0.0024 | 0.9637 | 0.7749 |
| naive_bayes | alpha=0.5 | none | 0.9933 | 0.8796 | 0.88 | 0.9328 | 0.0039 | 0.9634 | 0.7747 |
| naive_bayes | alpha=1.0 | none | 0.9932 | 0.8799 | 0.89 | 0.9316 | 0.0059 | 0.9630 | 0.7730 |
| logistic_regression | C=0.3 | none | 0.9935 | 0.8564 | 1.45 | 0.9278 | 0.1098 | 0.9609 | 0.7536 |
| logistic_regression | C=1.0 | none | 0.9932 | 0.8595 | 1.22 | 0.9286 | 0.0514 | 0.9612 | 0.7569 |
| logistic_regression | C=3.0 | none | 0.9930 | 0.8598 | 1.10 | 0.9304 | 0.0240 | 0.9620 | 0.7589 |
| random_forest | min_samples_leaf=1 | none | 0.9882 | 0.8403 | 2.50 | 0.9199 | 0.0705 | 0.9560 | 0.7346 |
| random_forest | min_samples_leaf=3 | none | 0.9898 | 0.8457 | 1.36 | 0.9170 | 0.2438 | 0.9549 | 0.7414 |

## Calibration of the selected model (naive_bayes)

| Model | Settings | Calibration | Top-3 | Top-3, 2 symptoms | Log loss, 2 symptoms | Macro F1 | Calibration error | MRR | MRR, 2 symptoms |
|---|---|---|---|---|---|---|---|---|---|
| naive_bayes | alpha=0.1 | none | 0.9938 | 0.8810 | 0.87 | 0.9328 | 0.0024 | 0.9637 | 0.7749 |
| naive_bayes | alpha=0.1 | sigmoid | 0.9922 | 0.8673 | 1.22 | 0.9325 | 0.0401 | 0.9629 | 0.7665 |
| naive_bayes | alpha=0.1 | isotonic | 0.9920 | 0.8652 | 2.89 | 0.9332 | 0.0060 | 0.9634 | 0.7626 |

**Selected:** naive_bayes, calibration none.

Rule: highest top-3 accuracy when only two symptoms are given, then full top-3, macro F1, calibration error, then the simpler model. Differences within 0.002 count as equal.

## Recall by condition (selected model)

Weakest with only two symptoms: malaria (0.52), typhoid (0.68), viral_fever (0.73).

| Condition | Recall@1 | Recall@3 | Recall@3, 2 symptoms |
|---|---|---|---|
| malaria | 0.890 | 0.975 | 0.520 |
| typhoid | 0.799 | 0.980 | 0.683 |
| viral_fever | 0.800 | 0.980 | 0.730 |
| food_poisoning | 0.825 | 0.995 | 0.735 |
| allergic_rhinitis | 0.938 | 0.983 | 0.752 |
| chikungunya | 0.980 | 0.995 | 0.759 |
| common_cold | 0.797 | 0.982 | 0.774 |
| chickenpox | 0.960 | 1.000 | 0.780 |
| flu | 0.910 | 0.985 | 0.799 |
| hepatitis_a | 0.985 | 1.000 | 0.819 |
| dengue | 0.875 | 0.995 | 0.850 |
| tonsillitis | 0.930 | 0.990 | 0.850 |
| tuberculosis | 0.975 | 0.995 | 0.870 |
| conjunctivitis | 0.963 | 0.990 | 0.880 |
| asthma | 0.972 | 0.995 | 0.897 |
| vertigo | 0.963 | 0.995 | 0.901 |
| gastroenteritis | 0.910 | 0.995 | 0.935 |
| migraine | 0.955 | 1.000 | 0.940 |
| uti | 0.998 | 1.000 | 0.940 |
| type2_diabetes | 1.000 | 1.000 | 0.940 |
| scabies | 0.821 | 1.000 | 0.980 |
| sinusitis | 0.938 | 1.000 | 0.982 |
| gerd | 1.000 | 1.000 | 0.993 |
| osteoarthritis | 0.983 | 1.000 | 0.995 |
| anaemia | 0.996 | 1.000 | 0.996 |
| ear_infection | 0.956 | 0.997 | 0.997 |
| sprain_strain | 1.000 | 1.000 | 0.997 |
| fungal_skin | 0.874 | 1.000 | 1.000 |
| hypothyroidism | 0.970 | 1.000 | 1.000 |
| period_pain | 1.000 | 1.000 | 1.000 |
