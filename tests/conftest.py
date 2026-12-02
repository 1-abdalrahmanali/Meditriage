import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest

from patients.patient import Patient
from ai.training import SYMPTOMS


def make_patient(pid=1, name="Test", priority=None, symptoms=(), **vitals):
    v = dict(heart_rate=75, temperature=36.8, oxygen=98, systolic=120, diastolic=80)
    v.update(vitals)
    p = Patient(pid, name, {s: int(s in symptoms) for s in SYMPTOMS}, v)
    p.priority = priority
    p.confidence = 90.0
    return p


@pytest.fixture
def patient_factory():
    return make_patient


@pytest.fixture
def feed_input(monkeypatch):
    """Replace input() with a list of scripted answers."""
    def _feed(answers):
        it = iter(answers)
        monkeypatch.setattr("builtins.input", lambda prompt="": next(it))
    return _feed
