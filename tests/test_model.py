import random

import pytest
from sklearn.metrics import accuracy_score

from ai.training import generate_dataset, SYMPTOMS
from ai.prediction import load_model, predict_priority, get_priority_name


@pytest.fixture(scope="module")
def model():
    return load_model()


def test_dataset_has_every_priority():
    counts = generate_dataset()["priority"].value_counts()
    for p in range(4):
        assert counts.get(p, 0) >= 1000, f"priority {p} has only {counts.get(p, 0)} rows"


def test_accuracy_on_fresh_data(model):
    # unseen data, same number of cases for every priority
    df = generate_dataset(cases_per_priority=1000, seed=123)
    acc = accuracy_score(df["priority"], model.predict(df.drop("priority", axis=1)))
    assert acc >= 0.82, acc


def test_prediction_types(model, patient_factory):
    pr, conf = predict_priority(model, patient_factory())
    assert isinstance(pr, int) and pr in (0, 1, 2, 3)
    assert 0 <= conf <= 100


def test_healthy_patient_is_low(model, patient_factory):
    pr, _ = predict_priority(model, patient_factory())
    assert get_priority_name(pr) == "LOW"


def test_severe_patient_is_critical(model, patient_factory):
    p = patient_factory(symptoms=("chest_pain", "shortness_breath"),
                        heart_rate=135, temperature=39, oxygen=86, systolic=85, diastolic=50)
    assert predict_priority(model, p)[0] == 0


def test_more_severe_never_lower_priority(model, patient_factory):
    mild = predict_priority(model, patient_factory(symptoms=("headache",)))[0]
    severe = predict_priority(model, patient_factory(symptoms=("chest_pain", "shortness_breath"), oxygen=88))[0]
    assert severe <= mild


def test_prediction_independent_of_dict_order(model, patient_factory):
    a = patient_factory(symptoms=SYMPTOMS, heart_rate=140, temperature=39.5, oxygen=86, systolic=85, diastolic=50)
    b = patient_factory(symptoms=SYMPTOMS, heart_rate=140, temperature=39.5, oxygen=86, systolic=85, diastolic=50)
    b.symptoms = dict(reversed(list(b.symptoms.items())))
    b.vital_signs = dict(reversed(list(b.vital_signs.items())))
    assert predict_priority(model, a) == predict_priority(model, b)
