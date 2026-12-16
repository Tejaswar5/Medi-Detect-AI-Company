from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from app.ml.symptom.feature_engineering import normalize_symptom
from app.ml.symptom.disease_info import DiseaseInfoEngine


BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_DIR = (
    BASE_DIR
    / "app"
    / "ml"
    / "symptom"
    / "artifacts"
)

RF_MODEL_PATH = (
    MODEL_DIR / "random_forest_symptom.joblib"
)

XGB_MODEL_PATH = (
    MODEL_DIR / "xgboost_symptom.joblib"
)


class SymptomPredictionEngine:

    def __init__(self):

        print("Loading symptom models...")

        # Load Random Forest
        self.rf_artifact = joblib.load(
            RF_MODEL_PATH
        )

        # Load XGBoost
        self.xgb_artifact = joblib.load(
            XGB_MODEL_PATH
        )

        self.rf_model = (
            self.rf_artifact["model"]
        )

        self.rf_encoder = (
            self.rf_artifact["label_encoder"]
        )

        self.vocabulary = (
            self.rf_artifact["vocabulary"]
        )

        self.xgb_model = (
            self.xgb_artifact["model"]
        )

        self.xgb_encoder = (
            self.xgb_artifact["label_encoder"]
        )

        self._validate_model_compatibility()

        # Disease information
        self.info_engine = (
            DiseaseInfoEngine()
        )

        print("Random Forest loaded.")
        print("XGBoost loaded.")

    def _validate_model_compatibility(self):
        if list(self.rf_artifact["vocabulary"]) != list(
            self.xgb_artifact["vocabulary"]
        ):
            raise RuntimeError("Model artifacts use different symptom vocabularies.")

        if list(self.rf_encoder.classes_) != list(self.xgb_encoder.classes_):
            raise RuntimeError("Model artifacts use different disease-label ordering.")

        expected_classes = np.arange(len(self.rf_encoder.classes_))
        for model_name, model in (
            ("Random Forest", self.rf_model),
            ("XGBoost", self.xgb_model),
        ):
            if model.n_features_in_ != len(self.vocabulary):
                raise RuntimeError(
                    f"{model_name} feature count does not match the vocabulary."
                )
            if not np.array_equal(model.classes_, expected_classes):
                raise RuntimeError(
                    f"{model_name} class indices do not match the label encoder."
                )
            feature_names = getattr(model, "feature_names_in_", None)
            if feature_names is not None and list(feature_names) != list(
                self.vocabulary
            ):
                raise RuntimeError(
                    f"{model_name} feature ordering does not match the vocabulary."
                )


    def create_feature_vector(self, symptoms):

        cleaned_symptoms = []

        for symptom in symptoms:

            symptom = normalize_symptom(
                symptom
            )

            if symptom:
                cleaned_symptoms.append(
                    symptom
                )

        symptom_set = set(
            cleaned_symptoms
        )

        vector = []

        for vocabulary_symptom in self.vocabulary:

            vector.append(
                1
                if vocabulary_symptom
                in symptom_set
                else 0
            )

        return pd.DataFrame(
            [vector],
            columns=self.vocabulary,
            dtype=np.float32,
        )

    def match_symptoms(self, symptoms):
        vocabulary = set(self.vocabulary)
        matched = []
        unrecognized = []
        seen_matched = set()
        seen_unrecognized = set()

        for symptom in symptoms:
            normalized = normalize_symptom(symptom)
            if not normalized:
                continue

            if normalized in vocabulary:
                if normalized not in seen_matched:
                    matched.append(normalized)
                    seen_matched.add(normalized)
            elif normalized not in seen_unrecognized:
                unrecognized.append(str(symptom).strip())
                seen_unrecognized.add(normalized)

        return {
            "matched_symptoms": matched,
            "unrecognized_symptoms": unrecognized,
        }


    def predict(
        self,
        symptoms,
        top_k=5
    ):

        X = self.create_feature_vector(
            symptoms
        )
        if not X.to_numpy().any():
            raise ValueError(
                "No submitted symptoms matched the model vocabulary."
            )

        # Random Forest probabilities
        rf_probabilities = (
            self.rf_model.predict_proba(X)[0]
        )

        # XGBoost probabilities
        xgb_probabilities = (
            self.xgb_model.predict_proba(X)[0]
        )

        # Combine both models
        combined_probabilities = (
            0.5 * rf_probabilities
            + 0.5 * xgb_probabilities
        )

        if (
            not np.all(np.isfinite(combined_probabilities))
            or np.any(combined_probabilities < 0)
        ):
            raise RuntimeError("Model returned invalid prediction probabilities.")

        probability_sum = float(combined_probabilities.sum())
        if probability_sum <= 0:
            raise RuntimeError("Model returned an empty probability distribution.")
        combined_probabilities = combined_probabilities / probability_sum

        # Top predictions
        top_indices = (
            np.argsort(
                combined_probabilities
            )[::-1][:top_k]
        )

        results = []

        for index in top_indices:

            disease = (
                self.rf_encoder
                .inverse_transform([index])[0]
            )

            confidence = (
                combined_probabilities[index]
            )

            info = (
                self.info_engine
                .get_disease_info(disease)
            )

            if info is None:
                continue

            results.append(
                {
                    "disease": disease,
                    "confidence": float(
                        confidence
                    ),
                    "organ_affected": (
                        info["organ_affected"]
                    ),
                    "system": (
                        info["system"]
                    ),
                    "recommended_tests": (
                        info["recommended_tests"]
                    )
                }
            )

        return results