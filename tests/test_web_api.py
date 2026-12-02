import pytest

import web_app
from data_structures.linked_list import PatientLinkedList

GOOD = dict(heart_rate=80, temperature=37, oxygen=97, systolic=120, diastolic=80)


@pytest.fixture
def client():
    web_app.patient_queue = PatientLinkedList()
    web_app.next_patient_id = 1001
    web_app.treated_count = 0
    web_app.app.config["TESTING"] = True
    return web_app.app.test_client()


def register(client, name="Ali", symptoms=(), **vitals):
    v = dict(GOOD); v.update(vitals)
    return client.post("/api/patients", json=dict(name=name, symptoms=list(symptoms), vital_signs=v))


def test_index_page(client):
    r = client.get("/")
    assert r.status_code == 200 and b"Chest Pain" in r.data


def test_static_files(client):
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/style.css").status_code == 200


def test_register_and_queue_order(client):
    r = register(client, "Mild")
    assert r.status_code == 201
    r = register(client, "Severe", ["chest_pain", "shortness_breath"],
                 heart_rate=135, temperature=39, oxygen=86, systolic=85, diastolic=50)
    body = r.get_json()
    assert body["patient"]["priority_name"] == "CRITICAL"
    assert body["patient"]["position"] == 1
    assert [p["name"] for p in body["queue"]] == ["Severe", "Mild"]
    assert body["patient"]["id"] == 1002
    assert body["stats"]["total"] == 2


def test_string_numbers_accepted(client):
    r = register(client, heart_rate="80", temperature="37.5")
    assert r.status_code == 201


def test_name_trimmed(client):
    assert register(client, "  Ali  ").get_json()["patient"]["name"] == "Ali"


@pytest.mark.parametrize("field,value", [
    ("heart_rate", 10), ("heart_rate", 251), ("heart_rate", "abc"), ("heart_rate", None),
    ("heart_rate", 72.5), ("heart_rate", "72.5"), ("heart_rate", True),
    ("temperature", "nan"), ("temperature", "inf"), ("temperature", 50),
    ("oxygen", 101), ("oxygen", -1), ("systolic", 0), ("diastolic", 0),
])
def test_bad_vitals_rejected(client, field, value):
    r = register(client, **{field: value})
    assert r.status_code == 400
    assert field in r.get_json()["errors"]


def test_diastolic_must_be_below_systolic(client):
    r = register(client, systolic=80, diastolic=120)
    assert r.status_code == 400 and "diastolic" in r.get_json()["errors"]


def test_empty_name_rejected(client):
    assert "name" in register(client, "   ").get_json()["errors"]


def test_very_long_name_rejected(client):
    assert register(client, "x" * 500).status_code == 400


def test_unknown_symptom_rejected(client):
    assert "symptoms" in register(client, symptoms=["sneezing"]).get_json()["errors"]


@pytest.mark.parametrize("payload", [
    [1, 2, 3],
    "hello",
    {"name": "A", "symptoms": "fever", "vital_signs": GOOD},
    {"name": "A", "symptoms": [], "vital_signs": [1, 2]},
    {"name": ["A"], "symptoms": [], "vital_signs": GOOD},
    {"name": "A", "symptoms": [{"x": 1}], "vital_signs": GOOD},
])
def test_malformed_requests_return_400_not_500(client, payload):
    r = client.post("/api/patients", json=payload)
    assert r.status_code == 400


def test_no_json_body(client):
    assert client.post("/api/patients", data="x").status_code == 400


def test_failed_registration_does_not_use_an_id(client):
    register(client, "")
    assert register(client).get_json()["patient"]["id"] == 1001


def test_call_next(client):
    register(client, "First")
    register(client, "Second")
    r = client.post("/api/queue/next")
    body = r.get_json()
    assert r.status_code == 200 and body["patient"]["name"] == "First"
    assert body["stats"]["total"] == 1 and body["stats"]["treated"] == 1
    assert body["queue"][0]["position"] == 1


def test_call_next_empty(client):
    assert client.post("/api/queue/next").status_code == 404


def test_stats_endpoint(client):
    register(client)
    s = client.get("/api/stats").get_json()
    assert s["total"] == 1 and len(s["by_priority"]) == 4


def test_unknown_route_404(client):
    assert client.get("/api/nothing").status_code == 404


def test_duplicate_symptoms_ok(client):
    r = register(client, symptoms=["fever", "fever"])
    assert r.status_code == 201 and r.get_json()["patient"]["symptoms"] == ["fever"]


def test_api_errors_are_json(client):
    r = client.get("/api/nothing")
    assert r.status_code == 404 and r.is_json
    r = client.get("/api/patients")
    assert r.status_code == 405 and r.is_json
