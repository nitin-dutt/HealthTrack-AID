# HealthTrack Symptom Checker

<p align="center">
  <strong>Tell it how you feel. Walk into the clinic prepared.</strong><br>
  A web app that turns a patient's symptoms into likely conditions, confidence scores and a one-page summary for the doctor.
</p>

<p align="center">
  <a href="https://github.com/nitin-dutt/HealthTrack-AID/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/nitin-dutt/HealthTrack-AID/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.11" src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-Model-F7931E?style=flat-square&logo=scikitlearn&logoColor=white">
  <img alt="Hugging Face" src="https://img.shields.io/badge/Hugging_Face-Text_matching-FFD21E?style=flat-square&logo=huggingface&logoColor=black">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white">
</p>

> This is an educational prototype built for the HealthTrack AI brief. It is not a diagnostic tool.

## Overview

People often reach a doctor unsure how to describe what they feel. HealthTrack lets a patient pick symptoms or type them in everyday words, shows three possible conditions with model confidence, asks a follow-up question when it isn't sure, and produces a summary they can take to the appointment. It is meant for any patient, and it is plain enough for someone who is not comfortable with technology.

## Features

### 1. Symptom input
- Search, quick-add buttons or a full list of over 100 symptoms. Chosen ones sit in the search box and can be removed with one tap.
- Free text in everyday language. "Loose motions" is read as diarrhoea, and "no fever" is left out.
- A local Hugging Face model guesses wording the list does not know. The patient confirms every guess.
- Submitting nothing shows "Please enter at least one symptom".

### 2. Predictions
- Three conditions out of 30, chosen to include illnesses common in India, each with a confidence score and the symptoms that support it.
- With little to go on, the result is marked low confidence and offers one-tap follow-up symptoms.
- Each condition also lists up to five symptoms common with it that you didn't mention, to tap if you have them.
- If nothing can be predicted, it shows "Unable to predict conditions at this time" with a hint.

### 3. Safety
- A cough or fever lasting two weeks or more adds advice to see a doctor and ask about a TB test, following the [National TB Elimination Programme](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/NTEPTrainingModules1to4.pdf).
- Emergency symptoms such as chest pain, coughing up blood, seizure or slurred speech bring up a warning to see a doctor.
- Words about self-harm show the Tele-MANAS helpline (14416).
- These are fixed rules. The emergency and self-harm warnings work even when the model cannot.

### 4. Summary and ease of use
- "Print or save this page" gives a one-page summary with symptoms, duration and severity.
- Three text sizes, and layouts for both laptop and phone.
- No accounts, no database, and no health data stored.

## How to use it

1. Open http://127.0.0.1:8000.
2. Pick your symptoms, search for them, or describe how you feel in your own words.
3. If you like, say how long you have had it and how bad it is, then press **Show results**.
4. If you typed in your own words, check the symptoms it found, then press **Yes, show results**.
5. Read the three possible conditions. Tap any symptom you also have, to narrow them down.
6. Press **Print or save this page** and take the summary to your doctor.

## Example

**Input: fever and chills.** The same request through the API is `POST /api/v1/predict` with `{"symptoms": ["fever", "chills"]}`.

**Output:** malaria 39%, viral fever 17% and common cold 13%. The result is marked low confidence and suggests symptoms to add.

![Results for fever and chills: three conditions, a low confidence note and follow-up symptoms](docs/images/example-fever-chills.png)

**After one tap on "Sweating",** malaria rises above 99%.

![Results for fever, chills and sweating: malaria is a strong match](docs/images/example-fever-chills-sweating.png)

## Technology stack

![The technologies used in each layer](docs/images/technology-stack.png)

<details>
<summary>Table as text</summary>

| Layer | Technologies |
|---|---|
| Backend | Python 3.11, FastAPI, Pydantic v2 |
| Frontend | Jinja2 templates, plain JavaScript and CSS |
| Model | scikit-learn (Bernoulli Naive Bayes), pandas, NumPy |
| Text matching | Alias list, `all-MiniLM-L6-v2` through sentence-transformers |
| Experiment tracking | MLflow (local) |
| Quality | pytest, ruff, GitHub Actions |
| Deployment | Docker |

</details>

## Architecture

![Offline model pipeline and the app's request flow](docs/images/architecture.png)

- **Two halves.** An offline pipeline builds the model. The app only loads it, once, at startup.
- **Thin routes.** Routes handle requests, services hold the logic, and schemas validate what comes in and goes out.
- **Checked model file.** Loading a model file can run code, so its hash is verified first.
- **Safety kept separate.** Urgent rules never depend on model scores.

## Project structure

```text
HealthTrack-AID/
├── app/
│   ├── main.py              app setup and error handling
│   ├── model_store.py       loads the model, ranks conditions, picks follow-ups
│   ├── schemas.py           request and response models
│   ├── messages.py          user-facing messages
│   ├── routes/              pages and JSON API
│   ├── services/            prediction, symptom tagging, text matching, safety
│   └── templates/, static/  pages, styles, scripts, fonts
├── ml/                      download, clean, generate, split, eda, train, evaluate, confusion
├── config/                  pipeline settings and pinned data sources
├── data/mappings/           symptom wordings, column mapping, conditions
├── models/                  trained model and its metadata
├── reports/                 cleaning, analysis, model selection, evaluation
├── tests/
├── Dockerfile
├── run.py                   one-command setup and start
└── requirements*.txt
```

## Getting started

You need Python 3.11 and Git. The trained model is included, so no data download is needed.

**Quick start: one command**

```bash
git clone https://github.com/nitin-dutt/HealthTrack-AID.git
cd HealthTrack-AID
python run.py
```

`run.py` creates a virtual environment, installs everything, downloads the text-matching model once (90 MB) and starts the app. Open http://127.0.0.1:8000. API documentation is at http://127.0.0.1:8000/docs.

The first run takes a few minutes because it installs PyTorch. `python run.py --test` runs the tests, and `--no-hf` gives a much smaller install without the model.

**Or step by step**

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt -r requirements-hf.txt
python -m ml.fetch_embedder
uvicorn app.main:app
```

**Or use Docker**

```bash
docker build -t healthtrack .
docker run -p 8000:8000 healthtrack
```

The image includes the text-matching model, so it is about 2.3 GB. `--build-arg HF=0` builds a 590 MB image without it.

## Running tests

```bash
pip install -r requirements-dev.txt
pytest
```

Over 500 tests cover validation, predictions, error messages, the text matcher, safety rules, the data pipeline and the model file. GitHub Actions runs lint and tests on every push, then builds the Docker image and sends it a test request.

## Results and model comparison

### Choosing the model

Naive Bayes, logistic regression, random forest and a baseline were compared with 5-fold grouped cross-validation. Top-3 accuracy could not separate the best two (both 0.994), so each was also tested with only two symptoms per case, which is closer to what patients type.

![Model comparison on six measures: Naive Bayes scores best](docs/images/model-comparison.png)

<details>
<summary>Table as text</summary>

| Model (best setting) | Top-3, all symptoms | Top-3, 2 symptoms | MRR, 2 symptoms | Log loss, 2 symptoms | Macro F1 | Calibration error |
|---|---|---|---|---|---|---|
| Naive Bayes (selected) | 0.994 | 0.881 | 0.775 | 0.87 | 0.933 | 0.002 |
| Logistic regression | 0.993 | 0.860 | 0.759 | 1.10 | 0.930 | 0.024 |
| Random forest | 0.990 | 0.846 | 0.741 | 1.36 | 0.917 | 0.244 |
| Baseline (most common) | 0.151 | 0.151 | 0.175 | 3.33 | 0.003 | - |

</details>

MRR (mean reciprocal rank) shows how high the right condition is ranked. Log loss penalises confident wrong answers, and calibration error shows how far the confidence scores can be trusted. Naive Bayes did best on all of them and is also the simplest and smallest. Extra calibration made it worse, so none is applied ([model selection](reports/model_selection.md)).

### Results

![Test set results overall and by data source](docs/images/test-results.png)

<details>
<summary>Table as text</summary>

| Test set, 1,990 rows | All rows | Dataset conditions | Generated conditions |
|---|---|---|---|
| Top-1 accuracy | 0.936 | 0.942 | 0.925 |
| Top-3 accuracy | 0.994 | 0.994 | 0.993 |
| Top-3 accuracy, 2 symptoms | 0.876 | 0.913 | 0.813 |
| Mean reciprocal rank | 0.964 | 0.967 | 0.958 |
| Mean reciprocal rank, 2 symptoms | 0.767 | 0.811 | 0.693 |
| Log loss, 2 symptoms | 0.92 | 0.66 | 1.36 |
| Macro F1 | 0.935 | 0.952 | 0.940 |
| Calibration error | 0.007 | 0.010 | 0.014 |

</details>

Results on generated conditions are weaker when only two symptoms are given. The evaluation fails if scores cross set thresholds ([evaluation](reports/evaluation.md)).

### Where the model gets confused

Out-of-fold predictions from cross-validation on the training data, with only two symptoms per case. Each row is a true condition, and each column is the condition ranked first.

![Confusion matrix with two symptoms: most mistakes are between conditions that share symptoms](docs/images/confusion-two-symptoms.svg)

| True condition | Ranked first instead | Share of its rows |
|---|---|---|
| Scabies | Fungal skin infection | 46% |
| Common cold | Ear infection | 30% |
| Osteoarthritis | Sprain or strain | 28% |
| Food poisoning | Gastroenteritis | 28% |
| Common cold | Sinusitis | 25% |

The mistakes are mostly between conditions that look alike: two itchy skin conditions, two stomach illnesses, two joint problems, and several nose, ear and throat illnesses that sinusitis tends to absorb. Malaria is hard from two symptoms, ranked first only 28% of the time. With all symptoms, the right condition is ranked first far more often (93.5% against 64.6%), which is why the app asks for more ([confusion analysis](reports/confusion.md)).

### Before and after Hugging Face matching

![Outside check before and after Hugging Face matching: top three rises from 52% to 74%](docs/images/hugging-face.png)

<details>
<summary>Table as text</summary>

| On 573 outside sentences | Alias list only | With Hugging Face |
|---|---|---|
| Sentences with a symptom recognised | 89.4% | 99.5% |
| Symptoms recognised per sentence | 2.69 | 4.16 |
| Right condition ranked first | 31.8% | 47.1% |
| Right condition in the top three | 52.0% | 74.3% |

</details>

These sentences come from outside the project, so this is a more realistic number than the test set. The "with Hugging Face" results assume every guess is accepted ([report](reports/external_check.md)). The matching threshold was set on separate phrases ([tuning](reports/semantic_tuning.md)), never on these sentences.

### Data behind these results

The starting point is [Disease-Symptom-Extensive-Clean](https://huggingface.co/datasets/dhivyeshrk/Disease-Symptom-Extensive-Clean) (MIT licence), pinned by revision and hash. Its original source is not documented.

Of the 30 conditions, 15 come from the dataset. The other 15, such as dengue and typhoid, have too few rows there or none, so their rows are generated from symptom lists on WHO, NHS and MedlinePlus pages. The generation weights are estimates, not medical statistics.

Cleaning maps 377 columns to about 100 symptoms, removes duplicates after the mapping and caps the rows per condition ([cleaning report](reports/cleaning.md), [analysis](reports/eda.md)). There are 7,959 training rows and 1,990 test rows, and no symptom pattern appears in both.

```bash
pip install -r requirements-ml.txt
python -m ml.download && python -m ml.clean && python -m ml.generate && python -m ml.split
python -m ml.train && python -m ml.evaluate && python -m ml.external_check
python -m ml.confusion
```

## Monitoring

| Endpoint | What it returns |
|---|---|
| `GET /health` | Whether the model is loaded and its version. 503 if it is not, which marks the Docker container unhealthy |
| `GET /metrics` | Counts of requests, errors, predictions, low-confidence results and unrecognised input |

The counts are held in memory and never include what a patient typed.

## Requirement coverage

![Each requirement and the test that checks it](docs/images/requirements.png)

<details>
<summary>Table as text</summary>

| Requirement | Test |
|---|---|
| Empty form shows "Please enter at least one symptom" | `test_empty_submission_shows_required_message` |
| Model returns conditions with confidence scores | `test_api_predict_returns_conditions_with_confidence` |
| Results show at least three conditions and can be saved | `test_results_show_at_least_three_conditions`, `test_results_page_has_print_button` |
| Shows "Unable to predict conditions at this time" when it cannot predict | `test_unrecognised_text_shows_required_message`, `test_model_failure_shows_required_message` |

</details>

## Design decisions and trade-offs

![Key decisions and the reason for each](docs/images/key-decisions.png)

<details>
<summary>Table as text</summary>

| Decision | Reason |
|---|---|
| Server-rendered pages, little JavaScript | Simple and testable |
| No database | A printout serves the patient, and no health data is held |
| Alias list first, then an embedding model for what it misses | Exact matches stay predictable, and the patient confirms every guess |
| Ask for more symptoms instead of requiring a minimum | The app must accept one symptom, and a third helps a lot |
| Generated rows only where data is missing | Keeps the share of dataset rows as high as possible |

</details>

## Privacy, security and limitations

- Nothing a patient types is stored or logged, and nothing is sent to outside services. The browser only remembers the chosen text size.
- Inputs are validated and length-limited, and page output is escaped. There is no login, since there are no accounts or records.
- Test scores show how well the model learned this data, not medical accuracy.
- About 37% of rows are generated, and results on them are weaker with two symptoms. With two symptoms, malaria is often missed.
- The model ignores age, sex, duration and how common an illness is, so it can rank a rare illness high. Fever with cough is an example. The training data has no age or sex columns, and duration is only used by the TB advice rule.
- Text matching can guess the wrong symptom, and it only understands simple negation.
- Urgent and self-harm warnings come from a fixed list of phrases, so other wording can slip past.

## Future improvements

- Clinically reviewed data, with age and sex as inputs.
- Realistic condition frequencies, so common illnesses rank higher.
- Regional language and multilingual input.
- Automated browser tests for the in-page behaviour.

## AI usage

AI tools were used as development assistants in building HealthTrack. They supported research and implementation, while the problem framing, architecture, design decisions, testing on the running app and final verification were handled by me.

### Tools used

![The AI tools used and how](docs/images/ai-tools.png)

<details>
<summary>Table as text</summary>

| Tool | How it was used |
|---|---|
| Claude Code | Research on datasets and methods, discussing architectural choices, writing the application, pipeline and tests, debugging, and drafting the symptom wordings, data mappings, generation weights, tuning phrases and documentation |

</details>

### Verification and responsibility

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
