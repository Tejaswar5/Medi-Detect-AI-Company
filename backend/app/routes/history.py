import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Patient, SymptomScreening, XRayScreening
from app.utils.auth_dependency import get_current_user


router = APIRouter(
    prefix="/api/v1/history",
    tags=["Screening History"]
)
logger = logging.getLogger(__name__)


# ============================================================
# GET ALL PATIENTS
# ============================================================

@router.get("/patients")
def get_patients(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    offset = (page - 1) * limit

    try:

        patient_query = db.query(Patient).filter(
            Patient.user_id == current_user["id"]
        )
        total_count = patient_query.count()
        patients = (
            patient_query
            .order_by(Patient.id.desc())
            .offset(offset)
            .limit(limit)
            .all()
            )

        return {
            "count": len(patients),
            "total_count": total_count,
            "page": page,
            "limit": limit,
            "patients": [
                {
                    "id": patient.id,
                    "name": patient.name,
                    "phone": patient.phone,
                    "email_id": patient.email_id,
                    "blood_group": patient.blood_group,
                    "age": patient.age,
                    "gender": patient.gender,
                    "created_at": patient.created_at,
                }
                for patient in patients
            ],
        }

    except Exception as error:
        logger.error(
            "Patient history request failed (%s)",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch patients. Please try again later."
        )


# ============================================================
# GET SYMPTOM SCREENING HISTORY
# ============================================================

@router.get("/symptoms")
def get_symptom_history(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    offset = (page - 1) * limit

    try:

        screening_query = (
            db.query(SymptomScreening)
            .join(Patient, SymptomScreening.patient_id == Patient.id)
            .filter(Patient.user_id == current_user["id"])
        )
        total_count = screening_query.count()
        screenings = (
            screening_query
            .order_by(SymptomScreening.id.desc())
            .offset(offset)
            .limit(limit)
            .all()
            )

        return {
            "count": len(screenings),
            "total_count": total_count,
            "page": page,
            "limit": limit,
            "screenings": [
                {
                    "id": screening.id,
                    "patient_id": screening.patient_id,
                    "symptoms": screening.symptoms,
                    "disease": screening.disease,
                    "confidence": screening.confidence,
                    "stage": screening.stage,
                    "organ_affected": screening.organ_affected,
                    "system": screening.system,
                    "recommended_tests": screening.recommended_tests,
                    "created_at": screening.created_at,
                }
                for screening in screenings
            ],
        }

    except Exception as error:
        logger.error(
            "Symptom history request failed (%s)",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch symptom history. Please try again later."
        )


# ============================================================
# GET X-RAY SCREENING HISTORY
# ============================================================

@router.get("/xray")
def get_xray_history(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    offset = (page - 1) * limit

    try:

        screening_query = (
            db.query(XRayScreening)
            .join(Patient, XRayScreening.patient_id == Patient.id)
            .filter(Patient.user_id == current_user["id"])
        )
        total_count = screening_query.count()
        screenings = (
            screening_query
            .order_by(XRayScreening.id.desc())
            .offset(offset)
            .limit(limit)
            .all()
            )

        return {
            "count": len(screenings),
            "total_count": total_count,
            "page": page,
            "limit": limit,
            "screenings": [
                {
                    "id": screening.id,
                    "patient_id": screening.patient_id,
                    "image_filename": screening.image_filename,
                    "disease": screening.disease,
                    "confidence": screening.confidence,
                    "class_probabilities": (
                        screening.class_probabilities
                    ),
                    "created_at": screening.created_at,
                }
                for screening in screenings
            ],
        }

    except Exception as error:
        logger.error(
            "X-ray history request failed (%s)",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch X-ray history. Please try again later."
        )