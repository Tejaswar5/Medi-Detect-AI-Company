from pathlib import Path

import joblib

from xgboost import XGBClassifier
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
print("MediDetect AI - XGBoost Symptom Model")
print("=" * 70)


# --------------------------------------------------
# Load dataset
# --------------------------------------------------

df = load_dataset()

print("\nDataset loaded:")
print(len(df))


# --------------------------------------------------
# Build symptom vocabulary
# --------------------------------------------------

vocabulary = build_symptom_vocabulary(df)

print("\nUnique symptoms:")
print(len(vocabulary))


# --------------------------------------------------
# Feature matrix
# --------------------------------------------------

X = create_feature_matrix(
    df,
    vocabulary
)

print("\nFeature matrix:")
print(X.shape)


# --------------------------------------------------
# Encode disease labels
# --------------------------------------------------

label_encoder = LabelEncoder()

y = label_encoder.fit_transform(
    df["disease"]
)

print("\nNumber of disease classes:")
print(len(label_encoder.classes_))


# --------------------------------------------------
# XGBoost - deployment-friendly configuration
# --------------------------------------------------

print("\nTraining XGBoost...")
print("Configuration:")
print("  n_estimators     = 80")
print("  max_depth        = 4")
print("  learning_rate    = 0.05")
print("  subsample        = 0.8")
print("  colsample_bytree = 0.8")
print("  tree_method      = hist")


model = XGBClassifier(
    n_estimators=80,
    max_depth=4,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="multi:softprob",
    num_class=len(label_encoder.classes_),
    eval_metric="mlogloss",
    tree_method="hist",
    random_state=42,
    n_jobs=-1
)


model.fit(
    X,
    y
)


print("\nXGBoost training completed.")


# --------------------------------------------------
# Save
# --------------------------------------------------

artifact = {
    "model": model,
    "label_encoder": label_encoder,
    "vocabulary": vocabulary
}


model_path = (
    MODEL_DIR
    / "xgboost_symptom.joblib"
)


joblib.dump(
    artifact,
    model_path,
    compress=3
)


# --------------------------------------------------
# Display model information
# --------------------------------------------------

model_size_mb = model_path.stat().st_size / (
    1024 * 1024
)

print("\nModel saved:")
print(model_path)

print("\nModel size:")
print(f"{model_size_mb:.2f} MB")

print("\nXGBoost model completed.")
print("=" * 70)