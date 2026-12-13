# Architecture

[Back to the README](../README.md)

![Offline model pipeline and the app's request flow](images/architecture.png)

- **Two halves.** An offline pipeline builds the model. The app only loads it, once, at startup.
- **Thin routes.** Routes handle requests, services hold the logic, and schemas validate what goes in and out.
- **Checked model file.** Its hash is verified before loading.
- **Safety kept separate.** Urgent rules never depend on model scores.

## Technology

| Layer | Technologies |
|---|---|
| Backend | Python 3.11, FastAPI, Pydantic v2 |
| Web pages | Jinja2 templates, plain JavaScript and CSS |
| Model | scikit-learn, pandas, NumPy |
| Text matching | Alias list, sentence-transformers |
| Experiment tracking | MLflow (local) |
| Quality and deployment | pytest, ruff, GitHub Actions, Docker |

## Project structure

```text
app/
├── main.py, schemas.py, messages.py
├── model_store.py       loads the model, ranks conditions, picks follow-ups
├── routes/              pages and JSON API
├── services/            prediction, symptom tagging, text matching, safety
└── frontend/            templates/ and static/ (styles, scripts, fonts)
ml/
├── preprocessing/       download, clean, generate, split, eda, mock_sample
├── training/            train, tune_semantic
└── evaluation/          evaluate, confusion, external_check
config/                  pipeline settings and pinned data sources
data/                    symptom mappings and the mock sample
models/                  trained model and its metadata
reports/                 written by the pipeline
tests/
run.py                   one-command setup and start
```
