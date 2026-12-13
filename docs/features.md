# Features

[Back to the README](../README.md)

## Input
- Search, quick-add buttons or a full list of over 100 symptoms. Chosen ones can be removed with one tap.
- Free text in everyday language. "Loose motions" is read as diarrhoea, and "no fever" is left out.
- A local Hugging Face model (`all-MiniLM-L6-v2`) guesses wording the list does not know. The patient confirms every guess. The matching threshold was [set on separate phrases](../reports/semantic_tuning.md).

## Results
- Three conditions out of 30, each with a confidence score and the symptoms that support it.
- With little to go on, the result is marked low confidence and offers follow-up symptoms.
- Each condition lists up to five other symptoms common with it, to tap if you have them.
- "Print or save this page" gives a one-page summary with symptoms, duration and severity.

## Safety
- A cough or fever lasting two weeks or more adds advice to ask about a TB test, following the [National TB Elimination Programme](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/NTEPTrainingModules1to4.pdf).
- Emergency symptoms such as chest pain, coughing up blood, seizure or slurred speech bring up a warning.
- Words about self-harm show the Tele-MANAS helpline (14416).
- These are fixed rules. The emergency and self-harm warnings work even when the model cannot.

## How to use it
1. Pick your symptoms, search for them, or describe how you feel.
2. If you like, say how long you have had it and how bad it is, then press **Show results**.
3. If you typed in your own words, check what was found, then press **Yes, show results**.
4. Tap any other symptom you have, then print or save the page for your doctor.

Three text sizes are available, and the layout works on laptop and phone. There are no accounts.

## Monitoring

| Endpoint | What it returns |
|---|---|
| `GET /health` | Whether the model is loaded and its version. 503 if it is not |
| `GET /metrics` | Counts of requests, errors, predictions, low-confidence results and unrecognised input |

Counts are held in memory and never include what a patient typed. API documentation is at `/docs` on the running app.

## Future work
- Automated browser tests for the in-page behaviour.
