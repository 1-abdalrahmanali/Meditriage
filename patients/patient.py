class Patient:

    def __init__(
        self,
        patient_id,
        name,
        symptoms,
        vital_signs
    ):

        self.patient_id = patient_id
        self.name = name

        self.symptoms = symptoms
        self.vital_signs = vital_signs

        self.priority = None
        self.confidence = None

def select_symptoms():

    symptoms_list = [
        "chest_pain",
        "shortness_breath",
        "fever",
        "headache",
        "abdominal_pain",
        "dizziness",
        "vomiting"
    ]

    symptoms = {
        symptom: 0
        for symptom in symptoms_list
    }

    print("\nSelect Symptoms:")

    for i, symptom in enumerate(symptoms_list, 1):

        print(f"{i}. {symptom.replace('_', ' ').title()}")

    print("Enter symptom numbers separated by commas.")
    print("Enter 0 if none apply.")

    while True:

        try:

            choices = input("Your choice: ")

            selected = [
                int(x.strip())
                for x in choices.split(",")
            ]

            if selected == [0]:
                return symptoms

            if not selected or any(
                x < 1 or x > len(symptoms_list)
                for x in selected
            ):
                raise ValueError

            for choice in selected:

                symptoms[symptoms_list[choice - 1]] = 1

            return symptoms

        except ValueError:

            print("Invalid selection. Try again.")

def get_vital_signs():

    print("\nEnter Vital Signs:")

    vital_signs = {}

    while True:

        try:

            vital_signs["heart_rate"] = int(
                input("Heart Rate (BPM): ")
            )

            vital_signs["temperature"] = float(
                input("Temperature (C): ")
            )

            vital_signs["oxygen"] = int(
                input("Oxygen Saturation (%): ")
            )

            vital_signs["systolic"] = int(
                input("Systolic Blood Pressure: ")
            )

            vital_signs["diastolic"] = int(
                input("Diastolic Blood Pressure: ")
            )

            if not (
                20 <= vital_signs["heart_rate"] <= 250
                and 25 <= vital_signs["temperature"] <= 45
                and 0 <= vital_signs["oxygen"] <= 100
                and 0 < vital_signs["systolic"] <= 300
                and 0 < vital_signs["diastolic"] <= 200
                and vital_signs["diastolic"] < vital_signs["systolic"]
            ):
                raise ValueError

            return vital_signs

        except ValueError:

            print("Invalid values. Please enter the vital signs again.")
            print("(Diastolic pressure must be lower than systolic.)")

def register_patient(patient_id):

    print("\n========== PATIENT REGISTRATION ==========")

    name = input("Patient Name: ").strip()

    while not name:

        print("Name cannot be empty.")

        name = input("Patient Name: ").strip()

    symptoms = select_symptoms()

    vital_signs = get_vital_signs()

    patient = Patient(
        patient_id,
        name,
        symptoms,
        vital_signs
    )

    return patient