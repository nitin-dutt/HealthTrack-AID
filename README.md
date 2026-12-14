# HealthTrack Symptom Checker

[![CI](https://github.com/nitin-dutt/HealthTrack-AID/actions/workflows/ci.yml/badge.svg)](https://github.com/nitin-dutt/HealthTrack-AID/actions/workflows/ci.yml)

A web app where a patient enters symptoms and gets three possible conditions with confidence scores, to prepare for a doctor's visit. Built for the HealthTrack AI brief.

> This is an educational prototype, not a diagnostic tool.

**Contents:** [Run it](#run-it) · [Architecture](#architecture) · [Requirements](#requirements-and-proof) · [Validation](#validation-and-security) · [Data](#data) · [Model](#model) · [Results](#results) · [Decisions and limits](#key-decisions-and-limitations) · [AI usage](#ai-usage)

## Run it

You need Python 3.11 and Git. The trained model is included.

```bash
git clone https://github.com/nitin-dutt/HealthTrack-AID.git
cd HealthTrack-AID
python run.py
```

Then open http://127.0.0.1:8000. The first run takes a few minutes because it installs PyTorch for the text-matching model. `python run.py --no-hf` gives a much smaller install without it, and `python run.py --test` runs the tests.

<details>
<summary>Step by step, or with Docker</summary>

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt -r requirements-hf.txt
python -m ml.fetch_embedder
uvicorn app.main:app
```

```bash
docker build -t healthtrack .   # about 2.3 GB; add --build-arg HF=0 for 590 MB
docker run -p 8000:8000 healthtrack
```

</details>

**Tests:** `pip install -r requirements-dev.txt`, then `pytest` (539 tests). GitHub Actions runs lint and the tests on every push, then builds the Docker image and sends it a test request.

## Architecture

![Architecture: the offline pipeline builds the model file; the FastAPI app validates symptoms, predicts and returns three conditions.](docs/images/architecture.png)

The numbers 1 to 4 mark where each requirement below is handled. More detail is in [docs/architecture.md](docs/architecture.md).

## Requirements and proof

| # | Requirement | Try this | You see | Test |
|---|---|---|---|---|
| 1 | **Must:** form with validation | Press **Show results** with nothing chosen | "Please enter at least one symptom" | `test_empty_submission_shows_required_message`, `test_api_empty_symptoms_returns_required_message` |
| 2 | **Must:** model predicts from a dataset | Choose **Fever** and **Chills** | Conditions with confidence scores | `test_api_predict_returns_conditions_with_confidence` |
| 3 | **Should:** results page with save | Same as above, then **Print or save this page** | Three conditions, and a one-page summary | `test_results_show_at_least_three_conditions`, `test_results_page_has_print_button` |
| 4 | **Should:** handle "no prediction" | Type `asdf qwerty` in your own words | "Unable to predict conditions at this time" | `test_unrecognised_text_shows_required_message`, `test_model_failure_shows_required_message` |
| 5 | **Could:** documented README | This page | Run steps, model overview, examples | |

**The thinking behind each**

| # | Choice | Why |
|---|---|---|
| 1 | Checked in the browser and again on the server, with **Show results** left clickable | The message appears at once, the API cannot be used to skip it, and a greyed-out button would not say what is missing |
| 2 | Models judged with only two symptoms per case | With every symptom they nearly tied, and patients mention only a few |
| 3 | Three conditions, low confidence flagged, saved by printing | A doctor can be handed a page, and no health data has to be stored |
| 4 | The same message for unmatched words and a failed model, each with its own hint | The patient learns what to do next, keeps their selection and still sees urgent warnings |
| 5 | One command, `python run.py` | A reviewer can run it without following setup steps |

**1. Validation**

![Error banner: Please enter at least one symptom](docs/images/error-no-symptoms.png)

**2 and 3. Input and output:** fever and chills give malaria 39%, viral fever 17% and common cold 13%, marked low confidence.

![Results for fever and chills with confidence scores, follow-up symptoms and a print button](docs/images/example-fever-chills.png)

Adding one symptom, sweating, takes malaria above 99% ([screenshot](docs/images/example-fever-chills-sweating.png)). The same request through the API:

```text
POST /api/v1/predict   {"symptoms": ["fever", "chills"]}

{"conditions": [{"label": "Malaria", "confidence": 0.389, ...},
                {"label": "Viral fever", "confidence": 0.166, ...},
                {"label": "Common cold", "confidence": 0.135, ...}],
 "low_confidence": true, ...}
```

**4. No prediction possible**

![Error banner: Unable to predict conditions at this time, with a hint](docs/images/error-unable.png)

**Beyond the brief:** free text with negation ("no fever"), a local Hugging Face model for everyday wording, follow-up symptoms, urgent-care and self-harm warnings, TB-test advice for a long cough or fever, and health endpoints. See [features](docs/features.md) and [architecture](docs/architecture.md).

## Validation and security

**Server-side validation** backs up every check in the browser, because anyone can call the API directly.

| Input | What happens | Test |
|---|---|---|
| No symptoms | "Please enter at least one symptom" | `test_api_empty_symptoms_returns_required_message` |
| Wrong type, unknown field, bad duration or severity, over 200 symptoms or 1,000 characters | Refused with status 422; the API names the field | `test_api_rejects_unknown_fields`, `test_invalid_duration_is_rejected_cleanly` |
| Unknown symptom names | Ignored; if none are left, "Unable to predict conditions at this time" | |
| Extra punctuation or symbols in free text (`fever!!! @@@ cough###`) | Tolerated: Fever and Cough are still found, and the patient confirms them | |
| HTML or script in free text | Shown as plain text, never run | `test_description_and_input_are_escaped` |

Free text is only used to find symptoms and to repeat the patient's words on their own page. Nothing a patient types is stored, logged or sent to another service. There is no login or rate limiting, as this is a local prototype.

## Data

A mock dataset of symptom sets for 30 conditions, including illnesses common in India. Three example rows ([sample with one row per condition](data/mock/sample.csv)):

| Condition | Symptoms | Source |
|---|---|---|
| Common cold | Fever, Chills, Headache, Ear pain, Cough, Vomiting | dataset |
| Dengue | Fever, Tiredness, Weakness, Body ache, Headache, Eye pain | generated |
| Tuberculosis | Fever, Night sweats, Cough, Cough with phlegm, Loss of appetite, Weight loss | generated |

- **15 conditions from a public dataset** ([Disease-Symptom-Extensive-Clean](https://huggingface.co/datasets/dhivyeshrk/Disease-Symptom-Extensive-Clean), MIT). Of its 246,945 rows, 6,289 are used after filtering to these conditions, removing duplicates and capping each at 500. Its original source is undocumented and its rows are noisy.
- **15 conditions generated** from WHO, NHS and MedlinePlus symptom lists, because the dataset has too few rows for them or none. The weights are estimates.
- **In total:** 7,959 training and 1,990 test rows with 103 symptoms ([cleaning](reports/cleaning.md), [analysis](reports/eda.md)).

**Not a trivial test:** no symptom pattern is in both training and test, and conditions share symptoms. With only two symptoms per case, top-ranked accuracy falls from 93.5% to 64.6%. For generated conditions, though, a good score only shows the model learned our own weights.

<details>
<summary>Training process: rebuild the data and model</summary>

```bash
pip install -r requirements-ml.txt
python -m ml.preprocessing.download && python -m ml.preprocessing.clean && python -m ml.preprocessing.generate && python -m ml.preprocessing.split
python -m ml.training.train && python -m ml.evaluation.evaluate && python -m ml.evaluation.external_check
python -m ml.evaluation.confusion && python -m ml.preprocessing.mock_sample
```

</details>

## Model

**Bernoulli Naive Bayes**, chosen from four candidates with 5-fold grouped cross-validation. I started with top-3 accuracy, macro F1 and calibration error. Top-3 tied, so I tested with two symptoms and added MRR and per-condition recall to see ranking quality and weak conditions. Naive Bayes was best there, and it is also the smallest and simplest.

| Candidate | Why I tried it |
|---|---|
| Naive Bayes | Every input is a yes or no symptom, which is what it is built for. It copes with a few hundred rows per condition and gives probabilities |
| Logistic regression | A simple linear model, to check whether Naive Bayes's assumption that symptoms are independent costs anything |
| Random forest | To check whether combinations of symptoms matter more than single ones |
| Baseline | What you score without looking at the symptoms |

| Model (best setting) | Top-3 | Top-3, 2 symptoms | MRR, 2 symptoms | Log loss, 2 symptoms | Macro F1 | Calibration error |
|---|---|---|---|---|---|---|
| **Naive Bayes** | 0.994 | **0.881** | **0.775** | **0.87** | 0.933 | 0.002 |
| Logistic regression | 0.993 | 0.860 | 0.759 | 1.10 | 0.930 | 0.024 |
| Random forest | 0.990 | 0.846 | 0.741 | 1.36 | 0.917 | 0.244 |
| Baseline | 0.151 | 0.151 | 0.175 | 3.33 | 0.003 | - |

MRR (mean reciprocal rank) shows how high the right condition is ranked. Per-condition recall in cross-validation shows the weakest with two symptoms: the right condition is in the top three for malaria 52% of the time, typhoid 68% and viral fever 73%. Extra calibration made the model worse, so none is applied ([model selection](reports/model_selection.md)).

## Results

**Test set**, used once, 1,990 rows ([evaluation](reports/evaluation.md)):

| Metric | All rows | Dataset conditions | Generated conditions |
|---|---|---|---|
| Top-1 accuracy | 0.936 | 0.942 | 0.925 |
| Top-3 accuracy | 0.994 | 0.994 | 0.993 |
| Top-3 accuracy, 2 symptoms | 0.876 | 0.913 | 0.813 |
| Macro F1 | 0.935 | 0.952 | 0.940 |
| Calibration error | 0.007 | 0.010 | 0.014 |

The weakest case on the test set is malaria with two symptoms: it is in the top three only 39% of the time.

**Outside check**, on 573 sentences from another source, which is the more realistic number ([report](reports/external_check.md)):

| | Alias list only | With Hugging Face, every guess accepted |
|---|---|---|
| Right condition ranked first | 31.8% | 47.1% |
| Right condition in the top three | 52.0% | 74.3% |

**Where it gets confused**, with two symptoms per case ([analysis](reports/confusion.md)). Scabies is read as a fungal skin infection 46% of the time, common cold as an ear infection 30%, and malaria is ranked first only 28% of the time.

![Confusion matrix with two symptoms](docs/images/confusion-two-symptoms.svg)

## Key decisions and limitations

| Decision | Reason |
|---|---|
| Server-rendered pages with a JSON API beside them | Simple and testable, and another frontend can use the API |
| Ask for more symptoms instead of requiring a minimum | The app must accept one symptom, and a third helps a lot |
| Alias list first, then an embedding model | Exact matches stay predictable, and the patient confirms every guess |
| Urgent warnings are fixed rules | They never depend on a model score |
| Model file checked by hash before loading | Loading a model file can run code |

**Limitations**

- Scores show how well the model learned this data, not medical accuracy.
- About 37% of rows are generated.
- The model ignores age, sex and how common an illness is, so it can rank a rare illness high. The data has no age or sex columns.
- Warnings and text matching rely on known phrases and simple negation, so some wording slips past.

**Next:** clinically reviewed data with age and sex, realistic condition frequencies, and regional language and multilingual input.

## AI usage

AI tools were used as development assistants. They supported research and implementation, while the problem framing, architecture, design decisions, testing on the running app and final verification were handled by me.

| Tool | How it was used |
|---|---|
| Claude Code | Research on datasets and methods, discussing architectural choices, writing the application, pipeline and tests, debugging, and drafting the symptom wordings, data mappings, generation weights, tuning phrases and documentation |

**What I verified or changed**

- Set the direction for data, features and design, and made the final decision on each.
- Ran the data pipeline and tried the application throughout.
- Caught a "100%" confidence display and had it changed to ">99%".
- Questioned an odd ranking for fever with cough, which led to testing the models with only two symptoms.
- Had warnings added for emergency phrases that were slipping through.
- Reworked the symptom box, text sizes and confirmation step after using them.
- Checked that lint, tests and the image build passed on GitHub before merging.

AI suggestions were treated as proposals to question, not answers to accept.

## Author

**Majji Nitin Dutt** · [@nitin-dutt](https://github.com/nitin-dutt)
