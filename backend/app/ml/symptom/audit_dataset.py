import hashlib
import json
from collections import defaultdict
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from app.ml.symptom.feature_engineering import (
    DATASET_PATH,
    extract_symptoms,
    normalize_symptom,
)
from app.ml.symptom.predict import RF_MODEL_PATH, XGB_MODEL_PATH


BASE_DIR = Path(__file__).resolve().parents[3]
REPORT_DIR = BASE_DIR / "reports"
CLEANED_DATASET_PATH = REPORT_DIR / "disease_information_cleaned.csv"
REPORT_PATH = REPORT_DIR / "symptom_dataset_quality_report.json"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _profile_groups(
    labels: pd.Series,
    symptom_lists: pd.Series,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    grouped_rows: dict[tuple[str, tuple[str, ...]], list[int]] = defaultdict(list)
    label_profiles: dict[tuple[str, ...], dict[str, set[str]]] = defaultdict(
        lambda: defaultdict(set)
    )

    for row_index, (label, symptoms) in enumerate(
        zip(labels.tolist(), symptom_lists.tolist())
    ):
        profile = tuple(sorted(set(symptoms)))
        grouped_rows[(str(label), profile)].append(row_index)
        label_profiles[profile][str(label)].add(str(row_index))

    duplicate_groups = [
        {
            "disease": label,
            "row_indexes_zero_based": indexes,
            "duplicate_rows": len(indexes),
            "symptoms": list(profile),
        }
        for (label, profile), indexes in grouped_rows.items()
        if len(indexes) > 1
    ]
    ambiguous_profiles = [
        {
            "row_indexes_zero_based": sorted(
                int(row_index)
                for rows in labels_by_profile.values()
                for row_index in rows
            ),
            "disease_labels": sorted(labels_by_profile),
            "symptoms": list(profile),
        }
        for profile, labels_by_profile in label_profiles.items()
        if len(labels_by_profile) > 1
    ]
    return duplicate_groups, ambiguous_profiles


def build_audit_report() -> tuple[dict[str, object], pd.DataFrame]:
    source_path = Path(DATASET_PATH)
    source = pd.read_csv(source_path)
    required_columns = {"disease_id", "disease", "symptoms", "symptom_count"}
    missing_columns = sorted(required_columns.difference(source.columns))
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {missing_columns}")

    symptom_lists = source["symptoms"].apply(extract_symptoms)
    labels = source["disease"].astype(str).str.strip()
    class_counts = labels.value_counts()
    duplicate_groups, ambiguous_profiles = _profile_groups(labels, symptom_lists)

    symptom_variants: dict[str, set[str]] = defaultdict(set)
    for raw_value in source["symptoms"].dropna().astype(str):
        for raw_symptom in raw_value.split(";"):
            normalized = normalize_symptom(raw_symptom)
            if normalized:
                symptom_variants[normalized].add(raw_symptom.strip())

    spelling_variants = {
        normalized: sorted(variants)
        for normalized, variants in symptom_variants.items()
        if len(variants) > 1
    }

    declared_counts = pd.to_numeric(source["symptom_count"], errors="coerce")
    actual_counts = symptom_lists.map(len)
    count_mismatches = declared_counts.ne(actual_counts)
    mismatch_rows = [
        {
            "row_index_zero_based": int(index),
            "disease_id": str(source.at[index, "disease_id"]),
            "disease": str(source.at[index, "disease"]),
            "declared": (
                None
                if pd.isna(declared_counts.at[index])
                else int(declared_counts.at[index])
            ),
            "normalized_token_count": int(actual_counts.at[index]),
        }
        for index in source.index[count_mismatches]
    ]

    class_frequency = {
        "one_record": int((class_counts == 1).sum()),
        "two_records": int((class_counts == 2).sum()),
        "three_or_four_records": int(class_counts.between(3, 4).sum()),
        "five_to_nine_records": int(class_counts.between(5, 9).sum()),
        "ten_or_more_records": int((class_counts >= 10).sum()),
    }

    cleaned = source.copy()
    cleaned["symptoms_normalized"] = symptom_lists.map(";".join)
    cleaned["symptom_count_recomputed"] = actual_counts.astype(int)
    row_flags: list[str] = []
    for index, row in source.iterrows():
        flags = []
        if bool(count_mismatches.at[index]):
            flags.append("symptom_count_mismatch")
        if not symptom_lists.at[index]:
            flags.append("empty_symptoms")
        if ";".join(symptom_lists.at[index]) == "no symptoms":
            flags.append("possible_no_symptoms_sentinel")
        row_flags.append(";".join(flags))
    cleaned["audit_flags"] = row_flags

    report: dict[str, object] = {
        "dataset": {
            "file": str(source_path.relative_to(BASE_DIR)),
            "sha256": _sha256(source_path),
            "rows": int(len(source)),
            "columns": list(source.columns),
            "missing_values_by_column": {
                str(column): int(count)
                for column, count in source.isna().sum().items()
            },
            "exact_duplicate_rows": int(source.duplicated(keep=False).sum()),
            "empty_symptom_rows": int(actual_counts.eq(0).sum()),
            "unique_disease_ids": int(source["disease_id"].nunique(dropna=True)),
            "duplicate_disease_ids": int(
                source["disease_id"].duplicated(keep=False).sum()
            ),
            "unique_disease_labels": int(labels.nunique()),
            "unique_normalized_symptoms": int(
                len({symptom for symptoms in symptom_lists for symptom in symptoms})
            ),
            "records_per_disease": {
                str(disease): int(count)
                for disease, count in class_counts.sort_index().items()
            },
            "class_frequency_bins": class_frequency,
            "rows_in_singleton_classes": int(
                labels.map(class_counts).eq(1).sum()
            ),
            "mean_symptoms_per_row": float(round(actual_counts.mean(), 4)),
            "median_symptoms_per_row": float(actual_counts.median()),
            "symptom_count_mismatches": mismatch_rows,
            "normalized_symptom_spelling_variants": spelling_variants,
            "duplicate_disease_symptom_profiles": duplicate_groups,
            "identical_symptom_profiles_with_multiple_labels": ambiguous_profiles,
            "patient_or_encounter_identifiers_present": any(
                "patient" in str(column).casefold()
                or "encounter" in str(column).casefold()
                for column in source.columns
            ),
            "provenance_in_dataset": False,
        },
        "limitations": [
            "This file contains disease profiles, not identifiable independent patient or encounter records.",
            "No dataset citation, source, or license is recorded in the CSV or project documentation inspected.",
            "Class-level train/test leakage cannot be ruled out or controlled with a patient/encounter identifier.",
            "Exact symptom profiles map to multiple disease labels; the CSV alone cannot resolve those differentials.",
            "Normalized symptom text is not a clinical synonym or spelling-correction system.",
        ],
        "cleaned_copy_transformations": [
            "The original source columns and all source rows are preserved.",
            "Added symptoms_normalized using the existing lowercase, punctuation, hyphen, and whitespace normalization.",
            "Added symptom_count_recomputed from normalized tokens; no clinical associations or disease labels are changed.",
            "Added audit_flags for count mismatches and empty or possible sentinel symptom lists.",
            "No rows are dropped; duplicate profiles and ambiguous labels are retained for clinical review.",
            "This mechanically normalized copy is not approved as training data.",
        ],
    }

    return report, cleaned


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report, cleaned = build_audit_report()
    source = pd.read_csv(DATASET_PATH)

    model_summaries = []
    loaded_artifacts = []
    for model_path in (RF_MODEL_PATH, XGB_MODEL_PATH):
        artifact = joblib.load(model_path)
        loaded_artifacts.append((model_path.stem, artifact))
        model = artifact["model"]
        model_summaries.append(
            {
                "file": model_path.name,
                "sha256": _sha256(model_path),
                "bytes": int(model_path.stat().st_size),
                "artifact_keys": sorted(artifact.keys()),
                "class_count": int(len(artifact["label_encoder"].classes_)),
                "feature_count": int(len(artifact["vocabulary"])),
                "feature_vocabulary_matches_model": bool(
                    list(model.feature_names_in_) == list(artifact["vocabulary"])
                ),
                "label_encoder_sha256": hashlib.sha256(
                    "\n".join(map(str, artifact["label_encoder"].classes_)).encode()
                ).hexdigest(),
                "vocabulary_sha256": hashlib.sha256(
                    "\n".join(map(str, artifact["vocabulary"])).encode()
                ).hexdigest(),
                "training_metadata_present": any(
                    key in artifact
                    for key in ("training_config", "dataset_sha256", "trained_at")
                ),
                "parameters": {
                    key: value
                    for key, value in model.get_params().items()
                    if key
                    in {
                        "n_estimators",
                        "max_depth",
                        "min_samples_leaf",
                        "max_features",
                        "class_weight",
                        "learning_rate",
                        "subsample",
                        "colsample_bytree",
                        "tree_method",
                        "random_state",
                    }
                },
            }
        )

    report["artifacts"] = model_summaries
    pneumonia_rows = source[
        source["disease"].astype(str).str.casefold() == "bacterial pneumonia"
    ]
    if not pneumonia_rows.empty:
        profile_symptoms = extract_symptoms(
            pneumonia_rows.iloc[0]["symptoms"]
        )
        matched = set(profile_symptoms)
        profile_results = {}
        ensemble_probabilities = []
        for model_name, artifact in loaded_artifacts:
            vector = [
                [int(symptom in matched) for symptom in artifact["vocabulary"]]
            ]
            features = pd.DataFrame(
                vector,
                columns=artifact["vocabulary"],
                dtype=np.float32,
            )
            probabilities = artifact["model"].predict_proba(features)[0]
            class_index = int(
                artifact["label_encoder"].transform(["Bacterial Pneumonia"])[0]
            )
            ensemble_probabilities.append(probabilities)
            profile_results[model_name] = {
                "bacterial_pneumonia_score": float(probabilities[class_index]),
                "top_label": str(
                    artifact["label_encoder"].inverse_transform(
                        [int(np.argmax(probabilities))]
                    )[0]
                ),
                "top_score": float(np.max(probabilities)),
            }
        ensemble = np.mean(ensemble_probabilities, axis=0)
        ensemble_index = int(
            loaded_artifacts[0][1]["label_encoder"].transform(
                ["Bacterial Pneumonia"]
            )[0]
        )
        profile_results["ensemble"] = {
            "bacterial_pneumonia_score": float(ensemble[ensemble_index]),
            "top_label": str(
                loaded_artifacts[0][1]["label_encoder"].inverse_transform(
                    [int(np.argmax(ensemble))]
                )[0]
            ),
            "top_score": float(np.max(ensemble)),
        }
        report["bacterial_pneumonia_dataset_profile_probe"] = {
            "source": "the dataset's sole Bacterial Pneumonia profile, not a user case",
            "symptoms": profile_symptoms,
            "scores": profile_results,
            "interpretation": (
                "Diagnostic reproduction only; these uncalibrated model scores "
                "are not clinical probabilities."
            ),
        }

    existing_evaluation_path = REPORT_DIR / "symptom_random_forest_evaluation.json"
    if existing_evaluation_path.is_file():
        evaluation = json.loads(
            existing_evaluation_path.read_text(encoding="utf-8")
        )
        report["existing_evaluation"] = {
            "model": evaluation.get("model"),
            "split": evaluation.get("split"),
            "dataset_rows_after_rare_class_exclusion": evaluation.get("dataset_rows"),
            "excluded_singleton_rows": evaluation.get("excluded_rare_class_rows"),
            "feature_count": evaluation.get("feature_count"),
            "accuracy": evaluation.get("classification_report", {}).get(
                "accuracy"
            ),
            "macro_f1": evaluation.get("macro_f1"),
            "weighted_f1": evaluation.get("weighted_f1"),
            "calibration_metrics_reported": False,
            "patient_independent_test_possible": False,
            "limitations": [
                "Only one 13-row holdout from this 644-row source file.",
                "The 581 singleton-class rows were excluded.",
                "The CSV has no patient/encounter identifiers for grouped holdout.",
                "The feature vocabulary is built before splitting.",
                "No XGBoost-only or ensemble evaluation is present.",
            ],
        }
    report["training_pipeline_audit"] = {
        "historical_random_forest_script_fit_all_rows": True,
        "historical_xgboost_script_fit_all_rows": True,
        "current_trainers_require_patient_grouped_splits": True,
        "current_trainers_write_candidates_only": True,
        "candidate_evaluation_status": "not_evaluated_do_not_deploy",
        "evaluation_script_compares_models": False,
        "evaluation_script_evaluates_ensemble": False,
        "evaluation_vocabulary_built_before_holdout": True,
        "artifact_dataset_fingerprint_recorded": False,
    }
    cleaned.to_csv(CLEANED_DATASET_PATH, index=False)
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Dataset rows: {report['dataset']['rows']}")
    print(f"Disease labels: {report['dataset']['unique_disease_labels']}")
    print(f"Normalized symptom terms: {report['dataset']['unique_normalized_symptoms']}")
    print(f"Dataset report: {REPORT_PATH}")
    print(f"Non-destructive cleaned copy: {CLEANED_DATASET_PATH}")


if __name__ == "__main__":
    main()
