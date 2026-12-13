"""User-facing messages. The first two are required verbatim by the brief."""

NO_SYMPTOMS = "Please enter at least one symptom"
UNAVAILABLE = "Unable to predict conditions at this time"

UNRECOGNISED_HINT = (
    "We couldn't match that to a symptom. Try words like fever, cough or loose motions, "
    "or pick from the list."
)
LOW_CONFIDENCE = "Low confidence: add more symptoms"
URGENT = "Please see a doctor promptly. In an emergency, call 112."
CRISIS = (
    "You are not alone. Please call Tele-MANAS on 14416 (free, day and night). "
    "If you are in danger now, call 112."
)
MODEL_DOWN = (
    "We can't give suggestions right now. Please try again later, "
    "or see a doctor if you feel unwell."
)
INVALID_REQUEST = "The request is not valid"
RETRY_HINT = "Your symptoms are kept. Please try again."
DISCLAIMER = (
    "This is an educational prototype, not a diagnosis. "
    "Please consult a healthcare provider."
)
