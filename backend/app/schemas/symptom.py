from typing import List

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
)
import re


# ============================================================
# SYMPTOM SCREENING REQUEST
# ============================================================

class SymptomPredictionRequest(BaseModel):

    patient_name: str = Field(
        ...,
        min_length=2,
        max_length=150,
    )

    phone: str = Field(
        ...,
        min_length=10,
        max_length=16,
    )

    email_id: EmailStr

    blood_group: str = Field(
        ...,
        min_length=2,
        max_length=3,
    )

    age: int = Field(
        ...,
        gt=0,
        le=120,
    )

    gender: str = Field(
        ...,
        min_length=1,
        max_length=30,
    )

    symptoms: List[str] = Field(
        ...,
        min_length=1,
        max_length=20,
    )


    # ========================================================
    # PATIENT NAME
    # ========================================================

    @field_validator("patient_name")
    @classmethod
    def validate_patient_name(
        cls,
        value: str,
    ) -> str:

        value = value.strip()

        if not value:
            raise ValueError(
                "Patient name cannot be empty."
            )

        if not re.fullmatch(
            r"[A-Za-z .'-]+",
            value,
        ):
            raise ValueError(
                "Patient name contains invalid characters."
            )

        return value


    # ========================================================
    # PHONE NUMBER
    # ========================================================

    @field_validator("phone")
    @classmethod
    def validate_phone(
        cls,
        value: str,
    ) -> str:

        value = value.strip()

        # Allow:
        # 9876543210
        # +919876543210

        if not re.fullmatch(
            r"\+?\d{10,15}",
            value,
        ):
            raise ValueError(
                "Please enter a valid phone number."
            )

        return value


    # ========================================================
    # BLOOD GROUP
    # ========================================================

    @field_validator("blood_group")
    @classmethod
    def validate_blood_group(
        cls,
        value: str,
    ) -> str:

        value = value.strip().upper()

        allowed_blood_groups = {
            "A+",
            "A-",
            "B+",
            "B-",
            "AB+",
            "AB-",
            "O+",
            "O-",
        }

        if value not in allowed_blood_groups:
            raise ValueError(
                "Invalid blood group."
            )

        return value


    # ========================================================
    # GENDER
    # ========================================================

    @field_validator("gender")
    @classmethod
    def validate_gender(
        cls,
        value: str,
    ) -> str:

        value = value.strip()

        allowed_genders = {
            "male",
            "female",
            "other",
        }

        if value.lower() not in allowed_genders:
            raise ValueError(
                "Invalid gender."
            )

        return value


    # ========================================================
    # SYMPTOMS
    # ========================================================

    @field_validator("symptoms")
    @classmethod
    def validate_symptoms(
        cls,
        value: List[str],
    ) -> List[str]:

        cleaned_symptoms = []

        for symptom in value:

            if not isinstance(
                symptom,
                str,
            ):
                continue

            symptom = symptom.strip()

            if not symptom:
                continue

            if len(symptom) > 100:
                raise ValueError(
                    "Each symptom must be 100 characters or less."
                )

            cleaned_symptoms.append(
                symptom
            )

        if not cleaned_symptoms:
            raise ValueError(
                "At least one valid symptom is required."
            )

        return cleaned_symptoms


# ============================================================
# PATIENT INFORMATION RESPONSE
# ============================================================

class PatientInformation(BaseModel):

    name: str
    phone: str
    email_id: str
    blood_group: str
    age: int
    gender: str


# ============================================================
# DISEASE PREDICTION RESPONSE
# ============================================================

class DiseasePrediction(BaseModel):

    disease: str
    confidence: float
    organ_affected: str
    system: str
    stage: str
    recommended_tests: str


class PredictionCandidate(BaseModel):

    disease: str

    model_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
    )


# ============================================================
# AI RECOMMENDATIONS
# ============================================================

class AIRecommendations(BaseModel):

    food_recommendations: List[str]

    precautions: List[str]

    general_guidance: List[str]

    when_to_seek_medical_help: List[str]


# ============================================================
# FINAL SYMPTOM RESPONSE
# ============================================================

class SymptomPredictionResponse(BaseModel):

    patient: PatientInformation

    prediction: DiseasePrediction

    top_candidates: List[PredictionCandidate]

    matched_symptoms: List[str]

    unrecognized_symptoms: List[str]

    score_interpretation: str

    emergency_guidance: str

    ai_recommendations: AIRecommendations

    disclaimer: str