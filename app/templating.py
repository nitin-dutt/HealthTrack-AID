from pathlib import Path

from fastapi.templating import Jinja2Templates

from app import messages
from app.model_store import SYMPTOMS

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
templates.env.globals.update(symptom_options=SYMPTOMS, disclaimer=messages.DISCLAIMER)
