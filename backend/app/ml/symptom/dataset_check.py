import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[3]

DATASET_PATH = BASE_DIR / "data" / "disease_information.csv"


print("=" * 60)
print("MediDetect AI - Symptom Dataset Check")
print("=" * 60)

print(f"\nDataset path:")
print(DATASET_PATH)

df = pd.read_csv(DATASET_PATH)

print("\nDataset loaded successfully!")

print("\nShape:")
print(df.shape)

print("\nColumns:")
for column in df.columns:
    print("-", column)

print("\nFirst 5 rows:")
print(df.head())

print("\nMissing values:")
print(df.isnull().sum())

print("\nUnique diseases:")
print(df["disease"].nunique())

print("\nDataset information:")
print(df.info())