from data_structures.linked_list import PatientLinkedList


def ids(q):
    out, cur = [], q.head
    while cur:
        out.append(cur.patient.patient_id)
        cur = cur.next
    return out


def test_empty_queue():
    q = PatientLinkedList()
    assert q.is_empty() and q.get_size() == 0
    assert q.remove_first() is None


def test_sorted_by_priority(patient_factory):
    q = PatientLinkedList()
    for pid, pr in [(1, 3), (2, 0), (3, 2), (4, 1)]:
        q.insert_sorted(patient_factory(pid, priority=pr))
    assert ids(q) == [2, 4, 3, 1]
    assert q.get_size() == 4


def test_same_priority_keeps_arrival_order(patient_factory):
    q = PatientLinkedList()
    for pid, pr in [(1, 1), (2, 0), (3, 1), (4, 0), (5, 1)]:
        q.insert_sorted(patient_factory(pid, priority=pr))
    assert ids(q) == [2, 4, 1, 3, 5]


def test_remove_first(patient_factory):
    q = PatientLinkedList()
    for pid, pr in [(1, 2), (2, 0)]:
        q.insert_sorted(patient_factory(pid, priority=pr))
    assert q.remove_first().patient_id == 2
    assert q.get_size() == 1
    assert q.remove_first().patient_id == 1
    assert q.is_empty() and q.get_size() == 0


def test_display_shows_priority_name(patient_factory, capsys):
    q = PatientLinkedList()
    q.insert_sorted(patient_factory(1, "Ali", priority=0))
    q.display()
    out = capsys.readouterr().out
    assert "Ali" in out
    assert "CRITICAL" in out


def test_display_empty(capsys):
    PatientLinkedList().display()
    assert "No patients registered" in capsys.readouterr().out
