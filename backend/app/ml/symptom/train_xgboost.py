from datetime import datetime, timezone
import hashlib
from pathlib import Path
from uuid import uuid4

import joblib

from xgboost import XGBClassifier
from sklearn.preprocessing import LabelEncoder

from app.ml.symptom.feature_engineering import (
    DATASET_PATH,
    load_dataset,
    build_symptom_vocabulary,
    create_feature_matrix,
)
from app.ml.symptom.training_data import get_training_rows


BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_DIR = (
    BASE_DIR
    / "app"
    / "ml"
    / "symptom"
    / "artifacts"
    / "candidates"
)


print("=" * 70)
print("MediDetect AI - XGBoost Candidate")
print("=" * 70)


# --------------------------------------------------
# Load dataset
# --------------------------------------------------

df = load_dataset()
training_df, split_summary = get_training_rows(df)

print("\nDataset loaded:")
print(len(training_df))


# --------------------------------------------------
# Build symptom vocabulary
# --------------------------------------------------

vocabulary = build_symptom_vocabulary(training_df)

print("\nUnique symptoms:")
print(len(vocabulary))


# --------------------------------------------------
# Feature matrix
# --------------------------------------------------

X = create_feature_matrix(
    training_df,
    vocabulary
)

print("\nFeature matrix:")
print(X.shape)


# --------------------------------------------------
# Encode disease labels
# --------------------------------------------------

label_encoder = LabelEncoder()

y = label_encoder.fit_transform(
    training_df["disease"]
)

print("\nNumber of disease classes:")
print(len(label_encoder.classes_))


# --------------------------------------------------
# XGBoost candidate configuration
# --------------------------------------------------

print("\nTraining XGBoost candidate...")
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
    "vocabulary": vocabulary,
    "metadata": {
        "model_version": f"xgb-candidate-{uuid4().hex}",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_sha256": hashlib.sha256(
            DATASET_PATH.read_bytes()
        ).hexdigest(),
        "training_rows": len(training_df),
        "split_rows": split_summary,
        "training_configuration": model.get_params(),
        "evaluation_status": "not_evaluated_do_not_deploy",
    },
}

MODEL_DIR.mkdir(parents=True, exist_ok=True)

model_path = MODEL_DIR / f"{artifact['metadata']['model_version']}.joblib"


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

print("\nCandidate saved for separate evaluation; it is not deployable.")
print("=" * 70)