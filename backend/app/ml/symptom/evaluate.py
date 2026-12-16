from pathlib import Path
import json

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.ensemble import RandomForestClassifier

from app.ml.symptom.feature_engineering import load_dataset, build_symptom_vocabulary, create_feature_matrix


BASE_DIR = Path(__file__).resolve().parents[3]
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    df = load_dataset()
    class_counts = df["disease"].astype(str).value_counts()
    eligible_classes = class_counts[class_counts >= 2].index
    excluded_rows = int((~df["disease"].astype(str).isin(eligible_classes)).sum())
    df = df[df["disease"].astype(str).isin(eligible_classes)].copy()
    vocabulary = build_symptom_vocabulary(df)
    X = create_feature_matrix(df, vocabulary)
    y = df["disease"].astype(str)

    class_count = int(y.nunique())
    stratify_labels = y if len(X) >= class_count * 5 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=stratify_labels,
    )

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=20,
        min_samples_leaf=2,
        max_features="sqrt",
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    report = classification_report(y_test, predictions, output_dict=True, zero_division=0)

    minimum_class_count = int(df["disease"].astype(str).value_counts().min())
    if minimum_class_count >= 5:
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        cv_scores = cross_val_score(model, X, y, cv=cv, scoring="f1_macro", n_jobs=-1)
        cv_output = {
            "folds": [float(value) for value in cv_scores],
            "mean": float(np.mean(cv_scores)),
            "standard_deviation": float(np.std(cv_scores)),
        }
    else:
        cv_output = {
            "performed": False,
            "reason": "Fewer than five examples remain for at least one eligible class.",
        }

    output = {
        "model": "RandomForest",
        "dataset_rows": int(len(df)),
        "feature_count": int(len(vocabulary)),
        "excluded_rare_class_rows": excluded_rows,
        "split": {"train": int(len(X_train)), "test": int(len(X_test)), "random_seed": 42},
        "macro_f1": float(f1_score(y_test, predictions, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_test, predictions, average="weighted", zero_division=0)),
        "cross_validation_macro_f1": cv_output,
        "classification_report": report,
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=sorted(y.unique())).tolist(),
        "class_labels": sorted(y.unique()),
    }

    output_path = REPORT_DIR / "symptom_random_forest_evaluation.json"
    output_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(output_path)


if __name__ == "__main__":
    main()
