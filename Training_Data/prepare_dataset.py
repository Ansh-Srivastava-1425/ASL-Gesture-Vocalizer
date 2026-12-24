
import csv
import os
import glob

DATA_FOLDER = "Training_Data"
OUTPUT_FILE = os.path.join(DATA_FOLDER, "asl_ABC_combined.csv")

FEATURES = [
    "thumb", "index", "middle", "ring", "little",
    "ax", "ay", "az", "gx", "gy", "gz"
]

LABELS = ["A", "B", "C"]

all_rows = []

for label in LABELS:
    pattern = os.path.join(
        DATA_FOLDER, f"asl_{label}_session_*.csv"
    )

    files = sorted(glob.glob(pattern))

    print(f"\n{label}: found {len(files)} session files")

    for filename in files:
        with open(filename, newline="") as file:
            reader = csv.DictReader(file)

            count = 0

            for row in reader:
                if row["label"] != label:
                    raise ValueError(
                        f"Incorrect label in {filename}"
                    )

                sample = {
                    feature: float(row[feature])
                    for feature in FEATURES
                }

                sample["label"] = label
                all_rows.append(sample)
                count += 1

            print(f"  {os.path.basename(filename)}: {count} samples")

with open(OUTPUT_FILE, "w", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=FEATURES + ["label"]
    )
    writer.writeheader()
    writer.writerows(all_rows)

print("\n===== DATASET PREPARATION COMPLETE =====")
print("Total samples:", len(all_rows))
print("Output:", OUTPUT_FILE)

for label in LABELS:
    count = sum(row["label"] == label for row in all_rows)
    print(f"Letter {label}: {count} samples")
