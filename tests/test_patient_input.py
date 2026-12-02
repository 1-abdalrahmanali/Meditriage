from patients.patient import select_symptoms, get_vital_signs, register_patient


def test_symptoms_valid(feed_input):
    feed_input(["1, 3"])
    s = select_symptoms()
    assert s["chest_pain"] == 1 and s["fever"] == 1 and sum(s.values()) == 2


def test_symptoms_none(feed_input):
    feed_input(["0"])
    assert sum(select_symptoms().values()) == 0


def test_symptoms_retry_on_bad_input(feed_input):
    feed_input(["", "abc", "9", "0,1", "2"])
    s = select_symptoms()
    assert s["shortness_breath"] == 1 and sum(s.values()) == 1


def test_symptoms_duplicates_ok(feed_input):
    feed_input(["2,2"])
    assert sum(select_symptoms().values()) == 1


def test_vitals_valid(feed_input):
    feed_input(["80", "37.2", "97", "120", "80"])
    assert get_vital_signs() == dict(heart_rate=80, temperature=37.2, oxygen=97, systolic=120, diastolic=80)


def test_vitals_retry_out_of_range(feed_input):
    feed_input(["300", "37", "97", "120", "80",
                "80", "37", "97", "120", "80"])
    assert get_vital_signs()["heart_rate"] == 80


def test_vitals_retry_not_a_number(feed_input):
    feed_input(["eighty", "80", "37", "97", "120", "80"])
    assert get_vital_signs()["heart_rate"] == 80


def test_vitals_reject_nan(feed_input):
    feed_input(["80", "nan", "97", "120", "80",
                "80", "37", "97", "120", "80"])
    assert get_vital_signs()["temperature"] == 37


def test_vitals_diastolic_must_be_below_systolic(feed_input):
    feed_input(["80", "37", "97", "80", "120",   # swapped
                "80", "37", "97", "120", "80"])
    v = get_vital_signs()
    assert v["systolic"] == 120 and v["diastolic"] == 80


def test_register_retries_empty_name(feed_input):
    feed_input(["   ", "Sara", "0", "80", "37", "97", "120", "80"])
    p = register_patient(1001)
    assert p.name == "Sara" and p.patient_id == 1001 and p.priority is None
