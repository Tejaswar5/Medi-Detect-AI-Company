import logging

from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy.orm import Session

from slowapi import Limiter
from slowapi.util import get_remote_address

from app.schemas.symptom import (
    SymptomPredictionRequest,
    SymptomPredictionResponse,
)

from app.ml.symptom.predict import SymptomPredictionEngine
from app.ml.symptom.predict import RF_MODEL_PATH, XGB_MODEL_PATH
from app.ml.symptom.stage_engine import calculate_stage
from app.services.ai_recommendation import AIRecommendationService

from app.database.connection import get_db
from app.database.models import Patient, SymptomScreening
from app.utils.auth_dependency import get_current_user


# ============================================================
# LOGGER
# ============================================================

logger = logging.getLogger(__name__)

EMERGENCY_GUIDANCE = (
    "This tool cannot assess emergencies. Seek immediate medical help for "
    "severe or rapidly worsening symptoms, including severe difficulty "
    "breathing, sudden confusion, or chest pain with shortness of breath. "
    "Do not wait for or rely on an AI score."
)


# ============================================================
# RATE LIMITER
# ============================================================

limiter = Limiter(
    key_func=get_remote_address
)


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/api/v1/symptom",
    tags=["Symptom Prediction"]
)


# ============================================================
# ML / AI SERVICES
# ============================================================

# IMPORTANT:
# Do not load the ML models during application startup.
# Render has limited memory and startup time.
prediction_engine = None

ai_recommendation_service = AIRecommendationService()


def get_prediction_engine():
    """
    Lazily load the symptom ML models.

    The models are loaded only when the first prediction
    request is received. Once loaded, the same engine is
    reused for subsequent requests.
    """

    global prediction_engine

    if prediction_engine is None:
        missing_artifacts = [
            str(path.name)
            for path in (RF_MODEL_PATH, XGB_MODEL_PATH)
            if not path.is_file()
        ]
        if missing_artifacts:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Symptom screening is unavailable because model artifacts "
                    "are missing: "
                    + ", ".join(missing_artifacts)
                    + ". Train the symptom models before enabling predictions."
                ),
            )

        logger.info(
            "Loading symptom prediction engine on first request..."
        )

        prediction_engine = SymptomPredictionEngine()

        logger.info(
            "Symptom prediction engine loaded successfully."
        )

    return prediction_engine


# ============================================================
# SYMPTOM PREDICTION
# ============================================================

@router.post(
    "/predict",
    response_model=SymptomPredictionResponse
)
@limiter.limit("10/minute")
def predict_disease(
    request: Request,
    data: SymptomPredictionRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    try:

        # ========================================================
        # 1. LOAD ML ENGINE WHEN NEEDED
        # ========================================================

        engine = get_prediction_engine()
        symptom_coverage = engine.match_symptoms(data.symptoms)


        # ========================================================
        # 2. AI SYMPTOM PREDICTION
        # ========================================================

        try:
            predictions = engine.predict(
                data.symptoms,
                top_k=5
            )
        except ValueError as error:
            raise HTTPException(
                status_code=422,
                detail=str(error),
            ) from error

        if not predictions:

            raise HTTPException(
                status_code=404,
                detail="No disease prediction generated."
            )

        top_prediction = predictions[0]

        disease = top_prediction["disease"]

        confidence = top_prediction["confidence"]


        # ========================================================
        # 3. CALCULATE PROTOTYPE STAGE
        # ========================================================

        stage = calculate_stage(
            confidence
        )


        # ========================================================
        # 4. GENERATE AI RECOMMENDATIONS
        # ========================================================

        recommendations = (
            ai_recommendation_service
            .generate_recommendations(
                disease=disease,
                age=data.age,
                gender=data.gender,
                symptoms=data.symptoms
            )
        )


        # ========================================================
        # 5. SAVE PATIENT
        # ========================================================

        patient = Patient(
            user_id=current_user["id"],

            name=data.patient_name,

            phone=data.phone,

            email_id=data.email_id,

            blood_group=data.blood_group,

            age=data.age,

            gender=data.gender
        )

        db.add(patient)

        # Generate patient ID without committing
        db.flush()


        # ========================================================
        # 6. SAVE SYMPTOM SCREENING
        # ========================================================

        screening = SymptomScreening(

            patient_id=patient.id,

            symptoms=data.symptoms,

            disease=disease,

            confidence=confidence,

            stage=stage,

            organ_affected=(
                top_prediction["organ_affected"]
            ),

            system=(
                top_prediction["system"]
            ),

            recommended_tests=(
                top_prediction["recommended_tests"]
            ),

            food_recommendations=(
                recommendations.get(
                    "food_recommendations",
                    []
                )
            ),

            precautions=(
                recommendations.get(
                    "precautions",
                    []
                )
            ),

            general_guidance=(
                recommendations.get(
                    "general_guidance",
                    []
                )
            ),

            when_to_seek_medical_help=(
                recommendations.get(
                    "when_to_seek_medical_help",
                    []
                )
            )
        )

        db.add(screening)


        # ========================================================
        # 7. COMMIT DATABASE TRANSACTION
        # ========================================================

        db.commit()

        db.refresh(patient)

        db.refresh(screening)


        # ========================================================
        # 8. RETURN RESPONSE
        # ========================================================

        return {

            "patient": {

                "name": patient.name,

                "phone": patient.phone,

                "email_id": patient.email_id,

                "blood_group": patient.blood_group,

                "age": patient.age,

                "gender": patient.gender
            },


            "prediction": {

                "disease": disease,

                "confidence": confidence,

                "organ_affected": (
                    top_prediction["organ_affected"]
                ),

                "system": (
                    top_prediction["system"]
                ),

                "stage": stage,

                "recommended_tests": (
                    top_prediction["recommended_tests"]
                )
            },

            "top_candidates": [
                {
                    "disease": prediction["disease"],
                    "model_score": prediction["confidence"],
                }
                for prediction in predictions
            ],

            "matched_symptoms": symptom_coverage["matched_symptoms"],

            "unrecognized_symptoms": (
                symptom_coverage["unrecognized_symptoms"]
            ),

            "score_interpretation": (
                "Uncalibrated model ranking score; not a clinical probability."
            ),

            "emergency_guidance": EMERGENCY_GUIDANCE,


            "ai_recommendations": recommendations,


            "disclaimer": (
                "This result is an AI-based screening output "
                "for informational purposes only and is not "
                "a medical diagnosis. Consult a qualified "
                "healthcare professional for clinical "
                "evaluation and treatment. The model score is "
                "not calibrated, is not a likelihood of disease, "
                "and cannot rule a condition in or out."
            )
        }


    # ============================================================
    # HTTP EXCEPTION
    # ============================================================

    except HTTPException:

        db.rollback()

        raise


    # ============================================================
    # UNEXPECTED ERROR
    # ============================================================

    except Exception as error:

        db.rollback()

        # Log the complete technical error on the backend.
        # Do NOT expose the internal exception to the client.

        logger.error(
            "Unexpected symptom analysis error (%s)",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Symptom analysis failed. "
                "Please try again later."
            )
        )