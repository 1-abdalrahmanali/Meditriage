"""
MediTriage web server.

Runs the same triage logic as main.py (Patient, the AI model, the
priority-sorted linked list and the statistics helpers) behind a
small JSON API, and serves the browser frontend from /templates
and /static.

Run:  python web_app.py   then open http://127.0.0.1:5000
"""

import math
import threading
from datetime import datetime

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from ai.training import SYMPTOMS, MODEL_PATH, train_model
from ai.prediction import load_model, predict_priority, get_priority_name, PRIORITIES
from patients.patient import Patient
from data_structures.linked_list import PatientLinkedList
from patient_stats import count_patients, count_by_priority

app = Flask(__name__)

# Same limits as get_vital_signs() in patients/patient.py
VITAL_RULES = {
    "heart_rate":  (int,   20, 250, "Heart rate must be between 20 and 250 BPM."),
    "temperature": (float, 25, 45,  "Temperature must be between 25 and 45 °C."),
    "oxygen":      (int,   0,  100, "Oxygen saturation must be between 0 and 100%."),
    "systolic":    (int,   1,  300, "Systolic pressure must be between 1 and 300."),
    "diastolic":   (int,   1,  200, "Diastolic pressure must be between 1 and 200."),
}

MAX_NAME_LENGTH = 100


def parse_number(value, cast):
    """Turn a JSON value (number or numeric text) into int/float, or raise ValueError."""
    if isinstance(value, bool) or value is None:
        raise ValueError
    if isinstance(value, str):
        value = value.strip()
        number = int(value) if cast is int else float(value)
    elif isinstance(value, (int, float)):
        if cast is int and isinstance(value, float) and not value.is_integer():
            raise ValueError
        number = cast(value)
    else:
        raise ValueError
    if isinstance(number, float) and not math.isfinite(number):
        raise ValueError
    return number


def get_model():
    """Load the saved model, training a new one if it is missing or unreadable."""
    if not MODEL_PATH.exists():
        print("No trained model found.")
        return train_model()
    try:
        return load_model()
    except Exception as error:  # e.g. saved with a different scikit-learn version
        print(f"Could not load saved model ({error}). Retraining...")
        return train_model()


model = get_model()
patient_queue = PatientLinkedList()
next_patient_id = 1001
treated_count = 0
lock = threading.Lock()


def patient_to_dict(patient, position=None):
    return {
        "id": patient.patient_id,
        "name": patient.name,
        "symptoms": [s for s, v in patient.symptoms.items() if v],
        "vital_signs": patient.vital_signs,
        "priority": patient.priority,
        "priority_name": get_priority_name(patient.priority),
        "confidence": round(patient.confidence, 2),
        "registered_at": getattr(patient, "registered_at", None),
        "position": position,
    }


def queue_as_list():
    items = []
    current = patient_queue.head
    position = 1
    while current is not None:
        items.append(patient_to_dict(current.patient, position))
        current = current.next
        position += 1
    return items


def stats_payload():
    counts = count_by_priority(patient_queue)
    return {
        "total": count_patients(patient_queue),
        "treated": treated_count,
        "by_priority": [
            {"priority": p, "name": PRIORITIES[p], "count": counts[p]}
            for p in sorted(counts)
        ],
    }


@app.get("/")
def index():
    return render_template(
        "index.html",
        symptoms=[(s, s.replace("_", " ").title()) for s in SYMPTOMS],
    )


@app.get("/api/queue")
def api_queue():
    with lock:
        return jsonify(queue=queue_as_list(), stats=stats_payload())


@app.get("/api/stats")
def api_stats():
    with lock:
        return jsonify(stats_payload())


@app.post("/api/patients")
def api_register():
    global next_patient_id
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(errors={"form": "Send the patient details as a JSON object."}), 400
    errors = {}

    name = data.get("name", "")
    name = name.strip() if isinstance(name, str) else ""
    if not name:
        errors["name"] = "Name cannot be empty."
    elif len(name) > MAX_NAME_LENGTH:
        errors["name"] = f"Name must be {MAX_NAME_LENGTH} characters or fewer."

    selected = data.get("symptoms") or []
    if not isinstance(selected, list) or not all(isinstance(s, str) for s in selected):
        errors["symptoms"] = "Symptoms must be a list of symptom names."
        selected = []
    unknown = [s for s in selected if s not in SYMPTOMS]
    if unknown:
        errors["symptoms"] = "Unknown symptom: " + ", ".join(unknown)
    symptoms = {s: int(s in selected) for s in SYMPTOMS}

    vitals_in = data.get("vital_signs")
    if not isinstance(vitals_in, dict):
        vitals_in = {}
    vital_signs = {}
    for key, (cast, low, high, message) in VITAL_RULES.items():
        try:
            value = parse_number(vitals_in.get(key), cast)
            if not (low <= value <= high):
                raise ValueError
            vital_signs[key] = value
        except (TypeError, ValueError):
            errors[key] = message

    if ("systolic" in vital_signs and "diastolic" in vital_signs
            and vital_signs["diastolic"] >= vital_signs["systolic"]):
        errors["diastolic"] = "Diastolic pressure must be lower than systolic."

    if errors:
        return jsonify(errors=errors), 400

    with lock:
        patient = Patient(next_patient_id, name, symptoms, vital_signs)
        patient.registered_at = datetime.now().strftime("%H:%M")

        priority, confidence = predict_priority(model, patient)
        patient.priority = priority
        patient.confidence = confidence

        patient_queue.insert_sorted(patient)
        next_patient_id += 1

        queue = queue_as_list()
        position = next(i["position"] for i in queue if i["id"] == patient.patient_id)
        return jsonify(
            patient=patient_to_dict(patient, position),
            queue=queue,
            stats=stats_payload(),
        ), 201


@app.post("/api/queue/next")
def api_call_next():
    """Remove the patient at the front of the queue (they are being seen)."""
    global treated_count
    with lock:
        patient = patient_queue.remove_first()
        if patient is None:
            return jsonify(error="The queue is empty."), 404
        treated_count += 1
        return jsonify(
            patient=patient_to_dict(patient),
            queue=queue_as_list(),
            stats=stats_payload(),
        )


@app.errorhandler(HTTPException)
def api_http_error(error):
    """Return JSON errors for API routes, normal error pages elsewhere."""
    if request.path.startswith("/api/"):
        return jsonify(error=error.description), error.code
    return error


@app.errorhandler(Exception)
def api_unexpected_error(error):
    app.logger.exception("Unexpected error")
    if request.path.startswith("/api/"):
        return jsonify(error="Something went wrong on the server. Try again."), 500
    return "Something went wrong on the server.", 500


if __name__ == "__main__":
    app.run(debug=False, port=5000)
