from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

from app.ml.symptom.feature_engineering import (
    load_dataset,
    build_symptom_vocabulary,
    create_feature_matrix,
)


BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_DIR = (
    BASE_DIR
    / "app"
    / "ml"
    / "symptom"
    / "artifacts"
)

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)


print("=" * 70)
print("MediDetect AI - Random Forest Symptom Model")
print("=" * 70)


# --------------------------------------------------
# 1. Load dataset
# --------------------------------------------------

df = load_dataset()

print("\nDataset loaded:")
print(len(df))


# --------------------------------------------------
# 2. Build symptom vocabulary
# --------------------------------------------------

vocabulary = build_symptom_vocabulary(df)

print("\nUnique symptoms:")
print(len(vocabulary))


# --------------------------------------------------
# 3. Create feature matrix
# --------------------------------------------------

X = create_feature_matrix(
    df,
    vocabulary
)

print("\nFeature matrix:")
print(X.shape)


# --------------------------------------------------
# 4. Disease labels
# --------------------------------------------------

label_encoder = LabelEncoder()

y = label_encoder.fit_transform(
    df["disease"]
)

print("\nDisease classes:")
print(len(label_encoder.classes_))


# --------------------------------------------------
# 5. Train deployment-friendly Random Forest
# --------------------------------------------------

print("\nTraining Random Forest...")
print("Configuration:")
print("  n_estimators     = 100")
print("  max_depth        = 20")
print("  min_samples_leaf = 2")
print("  max_features     = sqrt")
print("  class_weight     = balanced")


model = RandomForestClassifier(
    n_estimators=100,
    max_depth=20,
    min_samples_leaf=2,
    max_features="sqrt",
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)


model.fit(
    X,
    y
)


print("\nRandom Forest training completed.")


# --------------------------------------------------
# 6. Save model
# --------------------------------------------------

artifact = {
    "model": model,
    "label_encoder": label_encoder,
    "vocabulary": vocabulary
}


model_path = (
    MODEL_DIR
    / "random_forest_symptom.joblib"
)


joblib.dump(
    artifact,
    model_path,
    compress=3
)


# --------------------------------------------------
# 7. Display model information
# --------------------------------------------------

model_size_mb = model_path.stat().st_size / (
    1024 * 1024
)

print("\nModel saved:")
print(model_path)

print("\nModel size:")
print(f"{model_size_mb:.2f} MB")

print("\nRandom Forest model completed.")
print("=" * 70)