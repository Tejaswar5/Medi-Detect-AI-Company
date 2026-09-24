from pathlib import Path

from app.ml.symptom.preprocessing import (
    load_dataset,
    prepare_symptoms
)


BASE_DIR = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    BASE_DIR
    / "data"
    / "disease_information.csv"
)


df = load_dataset(DATASET_PATH)

df = prepare_symptoms(df)


print("=" * 60)
print("Symptom preprocessing test")
print("=" * 60)

print("\nRows:", len(df))

print("\nColumns:")
print(df.columns.tolist())

print("\nOriginal symptoms:")
print(df["symptoms"].iloc[0])

print("\nCleaned symptoms:")
print(df["symptoms_clean"].iloc[0])