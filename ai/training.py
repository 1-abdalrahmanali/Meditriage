import random
import pandas as pd
import joblib

from pathlib import Path
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

MODEL_PATH = Path(__file__).parent / "model.joblib"

SYMPTOMS = [
    "chest_pain",
    "shortness_breath",
    "fever",
    "headache",
    "abdominal_pain",
    "dizziness",
    "vomiting"
]

def random_case(rng):

    symptoms = {
        symptom: rng.randint(0, 1)
        for symptom in SYMPTOMS
    }

    heart_rate = rng.randint(50, 150)
    temperature = round(rng.uniform(35, 41), 1)
    oxygen = rng.randint(85, 100)

    systolic = rng.randint(75, 180)
    diastolic = rng.randint(45, 115)

    # Keep diastolic below systolic, as in real readings
    if diastolic >= systolic:
        diastolic = systolic - rng.randint(10, 40)

    # Synthetic educational scoring only
    score = 0

    score += symptoms["chest_pain"] * 3
    score += symptoms["shortness_breath"] * 3
    score += symptoms["fever"]
    score += symptoms["headache"] * 0.5
    score += symptoms["abdominal_pain"]
    score += symptoms["dizziness"]
    score += symptoms["vomiting"] * 0.5

    score += max(0, abs(heart_rate - 85) - 20) / 10
    score += max(0, temperature - 37.5) * 1.5
    score += max(0, 96 - oxygen) * 0.5
    score += max(0, 110 - systolic) / 15
    score += max(0, 65 - diastolic) / 10

    if score >= 8:
        priority = 0

    elif score >= 5:
        priority = 1

    elif score >= 2.5:
        priority = 2

    else:
        priority = 3

    return {
        **symptoms,
        "heart_rate": heart_rate,
        "temperature": temperature,
        "oxygen": oxygen,
        "systolic": systolic,
        "diastolic": diastolic,
        "priority": priority
    }

def generate_dataset(cases_per_priority=5000, seed=42):

    # Purely random cases are mostly CRITICAL (about 73%) and almost
    # never LOW (about 1%), so the model never learned LOW.
    # Keep drawing cases until every priority has the same number.

    rng = random.Random(seed)

    groups = {0: [], 1: [], 2: [], 3: []}

    while any(len(rows) < cases_per_priority for rows in groups.values()):

        row = random_case(rng)

        if len(groups[row["priority"]]) < cases_per_priority:
            groups[row["priority"]].append(row)

    data = [row for rows in groups.values() for row in rows]

    rng.shuffle(data)

    return pd.DataFrame(data)

def train_model():

    print("Generating dataset...")

    dataset = generate_dataset()

    X = dataset.drop("priority", axis=1)
    y = dataset["priority"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    # Deeper tree: depth 6 was too shallow to separate the four levels
    model = DecisionTreeClassifier(
        max_depth=14,
        min_samples_leaf=5,
        random_state=42
    )

    print("Training AI Model...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print(f"Model Accuracy: {accuracy * 100:.2f}%")

    joblib.dump(model, MODEL_PATH)

    print("Model saved successfully!")

    return model

if __name__ == "__main__":
    train_model()