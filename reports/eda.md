# Exploratory analysis (training data only)

7,959 rows, 30 conditions, 103 symptom tags.

## Symptoms per row, by source

| Source | Rows | Mean | 10th percentile | 90th percentile |
|---|---|---|---|---|
| dataset | 5,021 | 5.18 | 3 | 7 |
| generated | 2,938 | 5.27 | 3 | 7 |

## Class balance

Largest to smallest class: 400 to 147 rows (2.7x).

## Each condition: rows, source and most frequent symptoms

| Condition | Rows | Source | Most frequent symptoms |
|---|---|---|---|
| allergic_rhinitis | 400 | dataset | headache 70%, watery_eyes 60%, ear_pain 54%, allergic_reaction 52%, sneezing 52% |
| conjunctivitis | 400 | dataset | watery_eyes 54%, eye_pain 54%, blocked_nose 52%, cough 50%, itchy_eyes 50% |
| uti | 400 | dataset | pelvic_pain 65%, painful_urination 53%, side_pain 52%, back_pain 52%, abdominal_pain 51% |
| osteoarthritis | 400 | dataset | hip_pain 65%, weakness 53%, body_ache 52%, back_pain 52%, foot_ankle_pain 51% |
| flu | 399 | dataset | headache 60%, sore_throat 60%, nausea 53%, chills 51%, body_ache 51% |
| gastroenteritis | 399 | dataset | abdominal_pain 57%, vomiting 54%, diarrhoea 54%, headache 54%, fever 53% |
| common_cold | 399 | dataset | chills 57%, ear_pain 54%, headache 54%, cough 52%, vomiting 52% |
| sprain_strain | 398 | dataset | foot_ankle_pain 64%, hand_wrist_pain 64%, headache 53%, back_pain 52%, low_back_pain 51% |
| asthma | 398 | dataset | breathlessness 66%, phlegm 60%, cough 53%, blocked_nose 53%, allergic_reaction 53% |
| sinusitis | 389 | dataset | sinus_pain 58%, blocked_nose 57%, sore_throat 56%, headache 54%, cough 53% |
| ear_infection | 342 | dataset | reduced_hearing 60%, ear_pain 56%, runny_nose 54%, blocked_nose 51%, fever 50% |
| anaemia | 228 | dataset | weakness 52%, fatigue 50%, dizziness 50%, heartburn 41%, blood_in_stool 39% |
| dengue | 200 | generated | fever 90%, body_ache 51%, headache 49%, eye_pain 41%, nausea 39% |
| chickenpox | 200 | generated | skin_rash 92%, itching 84%, skin_sores 58%, fever 57%, fatigue 42% |
| type2_diabetes | 200 | generated | frequent_urination 88%, excessive_thirst 87%, fatigue 64%, blurred_vision 56%, weight_loss 51% |
| viral_fever | 200 | generated | fever 88%, fatigue 62%, body_ache 56%, headache 55%, chills 48% |
| hypothyroidism | 200 | generated | fatigue 64%, weight_gain 62%, cold_intolerance 61%, constipation 55%, dry_skin 54% |
| food_poisoning | 200 | generated | diarrhoea 82%, abdominal_pain 67%, nausea 64%, vomiting 64%, weakness 51% |
| tonsillitis | 200 | generated | sore_throat 85%, swollen_tonsils 60%, swallowing_difficulty 57%, fever 55%, swollen_glands 54% |
| tuberculosis | 200 | generated | cough 92%, night_sweats 56%, fever 54%, weight_loss 53%, phlegm 52% |
| malaria | 200 | generated | fever 92%, chills 88%, sweating 59%, headache 52%, fatigue 48% |
| chikungunya | 199 | generated | joint_pain 88%, fever 84%, joint_stiffness 57%, body_ache 55%, joint_swelling 53% |
| typhoid | 199 | generated | fever 95%, fatigue 53%, headache 53%, weakness 52%, appetite_loss 49% |
| migraine | 199 | generated | headache 93%, nausea 62%, light_sensitivity 61%, blurred_vision 51%, fatigue 46% |
| hepatitis_a | 199 | generated | yellow_skin 89%, dark_urine 63%, fatigue 58%, nausea 54%, appetite_loss 48% |
| vertigo | 191 | generated | vertigo 83%, dizziness 62%, nausea 58%, vomiting 51%, headache 49% |
| period_pain | 163 | dataset | heavy_periods 59%, irregular_periods 58%, abdominal_pain 56%, period_pain 55%, pelvic_pain 54% |
| fungal_skin | 159 | dataset | scalp_problem 60%, pimples 57%, skin_sores 56%, itching 53%, hair_loss 53% |
| scabies | 151 | generated | itching 84%, skin_rash 68%, skin_sores 58%, pimples 55%, skin_swelling 54% |
| gerd | 147 | dataset | cough 63%, abdominal_pain 62%, swallowing_difficulty 59%, chest_tightness 53%, chest_pain 52% |

## Most common symptoms overall

| Symptom | Share of rows |
|---|---|
| fever | 37.6% |
| headache | 30.4% |
| cough | 24.0% |
| vomiting | 19.0% |
| nausea | 18.5% |
| sore_throat | 18.0% |
| fatigue | 17.0% |
| runny_nose | 16.3% |
| blocked_nose | 15.1% |
| weakness | 13.9% |
| abdominal_pain | 13.1% |
| chills | 12.9% |
| body_ache | 12.2% |
| ear_pain | 11.5% |
| appetite_loss | 10.9% |

## Symptoms seen mostly in one source

- Mostly dataset: allergic_reaction, arm_pain, back_pain, blocked_nose, blood_in_stool, blood_in_urine, chest_tightness, ear_fluid, eye_discharge, foot_ankle_pain, hand_wrist_pain, heartburn, hip_pain, irregular_periods, itchy_eyes, knee_pain, leg_pain, leg_swelling, low_back_pain, painful_urination, pelvic_pain, shoulder_pain, side_pain, sinus_pain, sneezing, swollen_eye, urine_retention, watery_eyes, wheezing
- Mostly generated: bloating, cold_intolerance, constipation, coughing_blood, dark_urine, excessive_thirst, joint_stiffness, light_sensitivity, neck_stiffness, night_sweats, ringing_ears, sweating, swollen_glands, swollen_tonsils, vertigo, weight_loss, yellow_skin

A model could use these to tell the sources apart, so metrics are reported separately by source.
