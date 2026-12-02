def count_patients(linked_list):

    return linked_list.get_size()

def count_by_priority(linked_list):

    counts = {
        0: 0,
        1: 0,
        2: 0,
        3: 0
    }

    current = linked_list.head

    while current is not None:

        priority = current.patient.priority

        counts[priority] += 1

        current = current.next

    return counts

def display_statistics(linked_list):

    counts = count_by_priority(linked_list)

    priorities = {
        0: "CRITICAL",
        1: "HIGH",
        2: "MODERATE",
        3: "LOW"
    }

    print("\n========== STATISTICS ==========")

    print("Total Patients:", count_patients(linked_list))

    for priority, count in counts.items():

        print(f"{priorities[priority]}: {count}")

    print("================================")