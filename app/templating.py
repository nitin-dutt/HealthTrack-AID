from pathlib import Path

from fastapi.templating import Jinja2Templates

from app import messages
from app.services.tagging import COMMON, SYMPTOMS, VOCABULARY

templates = Jinja2Templates(directory=Path(__file__).parent / "frontend" / "templates")
def percent(score: float) -> str:
    """Never display certainty: the model cannot be 100% or 0% sure of an illness."""
    if score > 0.99:
        return ">99%"
    if score < 0.01:
        return "<1%"
    return f"{score * 100:.0f}%"


templates.env.filters["percent"] = percent
templates.env.globals.update(model_down_message=messages.MODEL_DOWN, crisis_message=messages.CRISIS, no_symptoms_message=messages.NO_SYMPTOMS, urgent_message=messages.URGENT,
    vocabulary=VOCABULARY, symptom_labels=SYMPTOMS, common=COMMON, disclaimer=messages.DISCLAIMER
)
