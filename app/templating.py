from pathlib import Path

from fastapi.templating import Jinja2Templates

from app import messages
from app.services.tagging import COMMON, SYMPTOMS, VOCABULARY

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
templates.env.globals.update(
    vocabulary=VOCABULARY, symptom_labels=SYMPTOMS, common=COMMON, disclaimer=messages.DISCLAIMER
)
