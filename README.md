# MediTriage

AI-assisted patient triage: register patients, let the model assign a priority, and keep a queue sorted by urgency.

## Run the website

```
pip install -r requirements.txt
python web_app.py
```

Then open http://127.0.0.1:5000 in your browser.

The console version still works too: `python main.py`

## What's in the website

- **Triage desk**: register a patient (name, symptoms, vital signs). The model predicts the priority and confidence, and the patient is inserted into the priority-sorted linked list. Each waiting patient shows as a triage tag; out-of-range vitals are marked in red.
- **Call next patient**: removes the patient at the front of the queue (most urgent, longest waiting).
- **Statistics**: patients waiting by priority, patients called in, share of urgent cases.
- **How it works**: explanation of the flow and the priority levels.

## Project structure

```
web_app.py                  Flask server + JSON API (new)
templates/index.html        Website page (new)
static/style.css            Styles (new)
static/app.js               Frontend logic (new)
main.py                     Console app
ai/                         Model training and prediction
patients/patient.py         Patient class and console input
data_structures/linked_list.py   Priority queue
patient_stats.py            Statistics helpers
tests/                      Automated tests (66)
```

## Run the tests

```
pip install pytest
python -m pytest -q
```

## The AI model

The model is a decision tree (depth 14) trained on 20,000 synthetic cases, 5,000 for each priority, labelled by the scoring rule in `ai/training.py`. Training uses a fixed seed, so it gives the same model every time. Retrain with `python ai/training.py`.

Accuracy on unseen data with all four priorities equally represented is about 85%.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | /api/queue | Current queue and stats |
| GET | /api/stats | Stats only |
| POST | /api/patients | Register a patient |
| POST | /api/queue/next | Call in the next patient |

If `ai/model.joblib` is missing or was saved with an incompatible scikit-learn version, the server retrains it on startup.

Educational project: the model is trained on synthetic data. The scoring rule only counts high temperatures, so a very low temperature (hypothermia) is not treated as urgent. It must not be used for clinical decisions. Queue data lives in memory and resets when the server restarts.
