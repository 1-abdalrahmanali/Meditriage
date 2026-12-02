import joblib
import pandas as pd

from pathlib import Path

MODEL_PATH = Path(__file__).parent / "model.joblib"

PRIORITIES = {
    0: "CRITICAL",
    1: "HIGH",
    2: "MODERATE",
    3: "LOW"
}

def load_model():

    return joblib.load(MODEL_PATH)

def predict_priority(model, patient):

    data = {
        **patient.symptoms,
        **patient.vital_signs
    }

    patient_data = pd.DataFrame([data])

    # Use the same column order the model was trained with
    if hasattr(model, "feature_names_in_"):
        patient_data = patient_data[list(model.feature_names_in_)]

    prediction = int(model.predict(patient_data)[0])

    probabilities = model.predict_proba(patient_data)[0]

    confidence = max(probabilities) * 100

    return prediction, confidence

def get_priority_name(priority):

    return PRIORITIES[priority]