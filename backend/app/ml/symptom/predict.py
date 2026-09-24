from pathlib import Path

import joblib
import numpy as np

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

        # Disease information
        self.info_engine = (
            DiseaseInfoEngine()
        )

        print("Random Forest loaded.")
        print("XGBoost loaded.")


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

        return np.array(
            vector,
            dtype=np.float32
        ).reshape(1, -1)


    def predict(
        self,
        symptoms,
        top_k=5
    ):

        X = self.create_feature_vector(
            symptoms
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