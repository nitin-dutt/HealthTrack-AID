# HealthTrack Symptom Checker

A web app where patients enter their symptoms before a doctor's visit and see three possible conditions, each with a model confidence score.

**This is an educational prototype, not a diagnostic tool.**

## Run it

You need Python 3.11. The trained model is in the repository, so there is nothing to download first.

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-hf.txt
python -m ml.fetch_embedder     # one-time download of a 90 MB language model
uvicorn app.main:app
```

Open http://127.0.0.1:8000. API documentation is at `/docs`.

Or run it with Docker:

```bash
docker build -t healthtrack .
docker run -p 8000:8000 healthtrack
```

A small local Hugging Face model (`all-MiniLM-L6-v2`) guesses symptoms from wording the alias list does not know. Guesses are labelled on screen, the patient checks them before they are used, and clauses with "no" or "not" are never guessed. The app also runs without it: skip the two extra commands, or set `HEALTHTRACK_HF=0`. For a 590 MB image instead of 2.3 GB, build with `--build-arg HF=0`.

## What it does

- You can search for symptoms, click common ones, or describe how you feel in your own words. The app leaves out negations like "no fever", "no cold" .
- Results show three conditions with their confidence scores and the symptoms that match.
- If you give fewer than three symptoms, or the model is unsure, the app says so and offers follow-up symptoms you can add with one click.
- Urgent symptoms bring up a warning to see a doctor promptly, whatever the model predicts.
- "Save as PDF / Print" makes a one-page summary to take to the appointment. The app stores nothing.

## Example

Entering fever and chills gives three conditions, marks the result as low confidence and offers follow-up symptoms.

<!-- TODO after frontend cleanup: ![Results page for fever and chills](docs/images/example-result.png) -->

The same prediction is available from the API: `POST /api/v1/predict` with `{"symptoms": ["fever", "chills"]}`.

## Requirements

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

To run the tests:

```bash
pip install -r requirements-dev.txt
pytest
```

GitHub Actions runs lint and the tests on every push, then builds the Docker image and sends it a test request. The tests include the model's quality gate and its file hash.

## How it works

![Offline model pipeline and the app's request flow](docs/images/architecture.png)

Routes handle requests and services hold the logic. At startup the app checks the model file's hash, then loads the model once.

## Data

The starting point is [Disease-Symptom-Extensive-Clean](https://huggingface.co/datasets/dhivyeshrk/Disease-Symptom-Extensive-Clean) (MIT licence), pinned by revision and hash. Its original source is not documented.

The app covers 30 conditions, chosen to include illnesses common in India. 15 come from the dataset. The other 15, such as dengue and typhoid, have too few rows there or none, so their rows are generated from symptom lists on WHO, NHS and MedlinePlus pages. The generation weights are estimates, not medical statistics.

Cleaning maps 377 columns to 103 symptoms, removes duplicates after the mapping, and caps the rows per condition ([cleaning report](reports/cleaning.md), [analysis](reports/eda.md)). There are 7,959 training rows and 1,990 test rows, and no symptom pattern appears in both.

To rebuild from the raw data:

```bash
pip install -r requirements-ml.txt
python -m ml.download && python -m ml.clean && python -m ml.generate && python -m ml.split
python -m ml.train && python -m ml.evaluate && python -m ml.external_check
```

## Model

I compared Bernoulli Naive Bayes with logistic regression, random forest and a baseline, using 5-fold grouped cross-validation. Top-3 accuracy could not separate the best two (both 0.994), so I also tested each model with only two symptoms per case, which is closer to what patients type.

![Model comparison with two symptoms: Naive Bayes scores best](docs/images/model-comparison.png)

<details>
<summary>Table as text</summary>

| With two symptoms | Top-3 | Log loss |
|---|---|---|
| Naive Bayes | 0.881 | 0.87 |
| Logistic regression | 0.860 | 1.22 |
| Random forest | 0.846 | 1.36 |

</details>

Naive Bayes did best here and is also the simplest and smallest. Extra calibration made it worse, so the model is used as trained ([model selection](reports/model_selection.md)).

## Results

![Test set results with all symptoms and with two symptoms](docs/images/test-results.png)

<details>
<summary>Table as text</summary>

| Test set | All symptoms | Two symptoms |
|---|---|---|
| Top-3 accuracy | 0.994 | 0.876 |
| Mean reciprocal rank | 0.964 | 0.767 |

</details>

Macro F1 is 0.935 and calibration error is 0.007. The evaluation fails if scores cross set thresholds ([evaluation](reports/evaluation.md)).

I also checked the model on 573 sentences I did not write. The right condition was in the top three 52% of the time with the alias list alone, and 74% with Hugging Face matching, if every guess is accepted ([report](reports/external_check.md)). The matching threshold was set on separate phrases ([tuning](reports/semantic_tuning.md)), never on these sentences. About 1 guess in 9 named the wrong symptom on those phrases.

## Key decisions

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

## Limitations

- Test scores show how well the model recovers patterns in this data. They do not show medical accuracy, and wording the model has not seen scores much lower.
- About 37% of rows are generated, and results on them are weaker with two symptoms.
- With two symptoms, the model often misses malaria.
- The model ignores age, sex, duration and how common an illness is, so it can rank a rare illness high.
- The app only understands simple negation.

Next I would get clinically reviewed data, recognise more everyday wording, and add age and sex as inputs.

## AI usage

I used Claude Code (Anthropic) for research on datasets, design discussion, application and pipeline code, tests, and drafting this README.

I set the direction and made the design decisions, including the symptom search, follow-up questions, the added metrics and the conditions to cover. I ran the pipeline, tried the app, reviewed results (for example catching a "100%" confidence display) and made every commit.

<!-- Add anything else you checked or changed yourself. -->
