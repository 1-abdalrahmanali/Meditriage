PRIORITY_NAMES = {
    0: "CRITICAL",
    1: "HIGH",
    2: "MODERATE",
    3: "LOW"
}

class Node:

    def __init__(self, patient):

        self.patient = patient
        self.next = None

class PatientLinkedList:

    def __init__(self):

        self.head = None
        self.size = 0

    def is_empty(self):

        return self.head is None

    def insert_sorted(self, patient):

        new_node = Node(patient)

        # Insert at the beginning
        if (
            self.is_empty()
            or patient.priority < self.head.patient.priority
        ):

            new_node.next = self.head
            self.head = new_node

        else:

            current = self.head

            # Find the correct position
            while (
                current.next is not None
                and current.next.patient.priority <= patient.priority
            ):

                current = current.next

            new_node.next = current.next
            current.next = new_node

        self.size += 1

    def display(self):

        if self.is_empty():

            print("\nNo patients registered.")
            return

        current = self.head

        print("\n========== PATIENT QUEUE ==========")

        while current is not None:

            patient = current.patient

            print(f"\nID: {patient.patient_id}")
            print(f"Name: {patient.name}")
            print(f"Priority: {PRIORITY_NAMES[patient.priority]}")
            print(f"Confidence: {patient.confidence:.2f}%")

            print("----------------------------")

            current = current.next

    def remove_first(self):

        # Remove and return the highest-priority patient
        if self.is_empty():
            return None

        node = self.head
        self.head = node.next
        self.size -= 1

        return node.patient

    def get_size(self):

        return self.size