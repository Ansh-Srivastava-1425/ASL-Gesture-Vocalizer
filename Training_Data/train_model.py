
import csv
import glob
import os
import re
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

DATA_FOLDER = "Training_Data"
MODEL_FOLDER = "models"

FEATURES = [
    "thumb", "index", "middle", "ring", "little",
    "ax", "ay", "az", "gx", "gy", "gz"
]

LABELS = ["A", "B", "C"]

X_train, y_train = [], []
X_test, y_test = [], []

print("===== ASL AI MODEL TRAINING =====")

for label in LABELS:
    files = glob.glob(
        os.path.join(DATA_FOLDER, f"asl_{label}_session_*.csv")
    )

    files = sorted(
        files,
        key=lambda f: int(
            re.search(r"session_(\d+)", f).group(1)
        )
    )

    if len(files) < 2:
        raise ValueError(f"Not enough sessions for {label}")

    # Hold out the newest complete session for testing.
    train_files = files[:-1]
    test_file = files[-1]

    print(f"\nLetter {label}")
    print("Training sessions:", len(train_files))
    print("Testing session:", os.path.basename(test_file))

    for filename in train_files + [test_file]:
        is_test = filename == test_file

        with open(filename, newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                if row["label"] != label:
                    raise ValueError(
                        f"Incorrect label in {filename}"
                    )

                values = [float(row[f]) for f in FEATURES]

                if is_test:
                    X_test.append(values)
                    y_test.append(label)
                else:
                    X_train.append(values)
                    y_train.append(label)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

print("\nTraining Random Forest model...")

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("\n===== MODEL RESULTS =====")

accuracy = accuracy_score(y_test, predictions)
print(f"Test accuracy: {accuracy * 100:.2f}%")

print("\nClassification report:")
print(classification_report(
    y_test,
    predictions,
    labels=LABELS,
    zero_division=0
))

print("Confusion matrix (A, B, C):")
print(confusion_matrix(
    y_test,
    predictions,
    labels=LABELS
))

print("\nFeature importance:")
for name, importance in sorted(
    zip(FEATURES, model.feature_importances_),
    key=lambda x: x[1],
    reverse=True
):
    print(f"{name}: {importance:.4f}")

os.makedirs(MODEL_FOLDER, exist_ok=True)

model_path = os.path.join(
    MODEL_FOLDER, "asl_ABC_random_forest.joblib"
)

joblib.dump(model, model_path)

print("\nModel saved:", model_path)
print("Training completed!")
