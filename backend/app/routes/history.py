from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Patient, SymptomScreening, XRayScreening
from app.utils.auth_dependency import get_current_user


router = APIRouter(
    prefix="/api/v1/history",
    tags=["Screening History"]
)


# ============================================================
# GET ALL PATIENTS
# ============================================================

@router.get("/patients")
def get_patients(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    try:

        patients = (
            db.query(Patient)
            .filter(Patient.user_id == current_user["id"])
            .order_by(Patient.id.desc())
            .all()
            )

        return {
            "count": len(patients),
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

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch patients: {str(e)}"
        )


# ============================================================
# GET SYMPTOM SCREENING HISTORY
# ============================================================

@router.get("/symptoms")
def get_symptom_history(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    try:

        screenings = (
            db.query(SymptomScreening)
            .join(Patient, SymptomScreening.patient_id == Patient.id)
            .filter(Patient.user_id == current_user["id"])
            .order_by(SymptomScreening.id.desc())
            .all()
            )

        return {
            "count": len(screenings),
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

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch symptom history: {str(e)}"
        )


# ============================================================
# GET X-RAY SCREENING HISTORY
# ============================================================

@router.get("/xray")
def get_xray_history(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    try:

        screenings = (
            db.query(XRayScreening)
            .join(Patient, XRayScreening.patient_id == Patient.id)
            .filter(Patient.user_id == current_user["id"])
            .order_by(XRayScreening.id.desc())
            .all()
            )

        return {
            "count": len(screenings),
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

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch X-ray history: {str(e)}"
        )