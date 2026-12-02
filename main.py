from ai.training import train_model, MODEL_PATH
from ai.prediction import load_model, predict_priority, get_priority_name

from patients.patient import register_patient

from data_structures.linked_list import PatientLinkedList

from patient_stats import display_statistics

def display_menu():

    print("\n========== MediTriage ==========")

    print("1. Register New Patient")
    print("2. Display Patient Queue")
    print("3. View Statistics")
    print("4. Exit")

    print("================================")

def main():

    print("Welcome to MediTriage System!")

    # Load or train the AI model
    # (MODEL_PATH points inside the ai folder, so this works from any folder)
    if not MODEL_PATH.exists():

        print("\nNo trained model found.")

        model = train_model()

    else:

        try:

            model = load_model()

        except Exception as error:

            # e.g. the model was saved with a different scikit-learn version
            print(f"\nCould not load the saved model ({error}).")

            model = train_model()

    # Create patient linked list
    patient_queue = PatientLinkedList()

    patient_id = 1001

    while True:

        display_menu()

        choice = input("\nSelect an option: ")

        if choice == "1":

            patient = register_patient(patient_id)

            # AI Prediction
            priority, confidence = predict_priority(
                model,
                patient
            )

            patient.priority = priority
            patient.confidence = confidence

            # Display AI result
            print("\n========== AI RESULT ==========")

            print("Patient:", patient.name)

            print(
                "Priority:",
                get_priority_name(priority)
            )

            print(f"Confidence: {confidence:.2f}%")

            # Insert patient into Linked List
            patient_queue.insert_sorted(patient)

            print("\nPatient added successfully!")

            patient_id += 1

        elif choice == "2":

            patient_queue.display()

        elif choice == "3":

            display_statistics(patient_queue)

        elif choice == "4":

            print("\nThank you for using MediTriage!")

            break

        else:

            print("\nInvalid choice. Please try again.")

def run():

    try:

        main()

    except (KeyboardInterrupt, EOFError):

        print("\n\nThank you for using MediTriage!")

if __name__ == "__main__":

    run()