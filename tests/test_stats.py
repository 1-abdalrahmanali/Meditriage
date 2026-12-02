from data_structures.linked_list import PatientLinkedList
from patient_stats import count_patients, count_by_priority, display_statistics


def test_counts(patient_factory, capsys):
    q = PatientLinkedList()
    for pid, pr in [(1, 0), (2, 0), (3, 2), (4, 3)]:
        q.insert_sorted(patient_factory(pid, priority=pr))
    assert count_patients(q) == 4
    assert count_by_priority(q) == {0: 2, 1: 0, 2: 1, 3: 1}
    display_statistics(q)
    out = capsys.readouterr().out
    assert "Total Patients: 4" in out and "CRITICAL: 2" in out


def test_counts_empty():
    q = PatientLinkedList()
    assert count_patients(q) == 0
    assert count_by_priority(q) == {0: 0, 1: 0, 2: 0, 3: 0}
