import logging
from pathlib import Path
import base64
import re
import uuid

import cv2
import numpy as np

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
)

from pydantic import EmailStr
from sqlalchemy.orm import Session

from slowapi import Limiter
from slowapi.util import get_remote_address

from app.services.ai_recommendation import AIRecommendationService

from app.database.connection import get_db
from app.database.models import Patient, XRayScreening
from app.utils.auth_dependency import get_current_user


# ============================================================
# LOGGER
# ============================================================

logger = logging.getLogger(__name__)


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
    prefix="/api/v1/xray",
    tags=["X-Ray Prediction"],
)


# ============================================================
# SERVICES
# ============================================================

# IMPORTANT:
# Do not load the X-ray model during application startup.
# The model will be loaded only when the first X-ray
# prediction request is received.

prediction_engine = None

ai_recommendation_service = (
    AIRecommendationService()
)


def get_prediction_engine():
    """
    Lazily load the X-ray prediction model.

    The X-ray model is loaded only when the first
    X-ray prediction request is received.

    After loading, the same engine is reused for
    subsequent requests.
    """

    global prediction_engine

    if prediction_engine is None:

        logger.info(
            "Loading X-ray prediction engine on first request..."
        )
        
        from app.ml.xray.xray_predict import MODEL_PATH, XRayPredictionEngine
        if not MODEL_PATH.is_file():
            raise HTTPException(
                status_code=503,
                detail=(
                    "X-ray screening is unavailable because the trained model "
                    "checkpoint is missing."
                ),
            )
        prediction_engine = XRayPredictionEngine()

        logger.info(
            "X-ray prediction engine loaded successfully."
        )

    return prediction_engine


# ============================================================
# DIRECTORIES
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = (
    BASE_DIR
    / "data"
    / "xray"
    / "uploads"
)

OUTPUT_DIR = (
    BASE_DIR
    / "app"
    / "ml"
    / "xray"
    / "artifacts"
    / "api_results"
)


UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ============================================================
# IMAGE → BASE64
# ============================================================

def image_to_base64(image):
    """
    Convert an RGB OpenCV image to a PNG base64 string.
    """

    success, encoded_image = cv2.imencode(
        ".png",
        cv2.cvtColor(
            image,
            cv2.COLOR_RGB2BGR,
        ),
    )

    if not success:
        raise ValueError(
            "Failed to encode generated image."
        )

    encoded_bytes = (
        encoded_image.tobytes()
    )

    return base64.b64encode(
        encoded_bytes
    ).decode("utf-8")


# ============================================================
# X-RAY PATIENT INPUT VALIDATION
# ============================================================

def validate_patient_name(value: str) -> str:

    value = value.strip()

    if not value:
        raise HTTPException(
            status_code=422,
            detail="Patient name cannot be empty.",
        )

    if not re.fullmatch(
        r"[A-Za-z .'-]+",
        value,
    ):
        raise HTTPException(
            status_code=422,
            detail="Patient name contains invalid characters.",
        )

    return value


def validate_phone(value: str) -> str:

    value = value.strip()

    if not re.fullmatch(
        r"\+?\d{10,15}",
        value,
    ):
        raise HTTPException(
            status_code=422,
            detail="Please enter a valid phone number.",
        )

    return value


def validate_blood_group(value: str) -> str:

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
        raise HTTPException(
            status_code=422,
            detail="Invalid blood group.",
        )

    return value


def validate_gender(value: str) -> str:

    value = value.strip()

    allowed_genders = {
        "male",
        "female",
        "other",
    }

    if value.lower() not in allowed_genders:
        raise HTTPException(
            status_code=422,
            detail="Invalid gender.",
        )

    return value


# ============================================================
# X-RAY PREDICTION
# ============================================================

@router.post("/predict")
@limiter.limit("5/minute")
async def predict_xray(

    request: Request,

    patient_name: str = Form(
        ...,
        min_length=2,
        max_length=150,
    ),

    phone: str = Form(
        ...,
        min_length=10,
        max_length=15,
    ),

    email_id: EmailStr = Form(...),

    blood_group: str = Form(
        ...,
        min_length=1,
        max_length=10,
    ),

    age: int = Form(
        ...,
        gt=0,
        le=120,
    ),

    gender: str = Form(
        ...,
        min_length=1,
        max_length=30,
    ),

    image: UploadFile = File(...),

    db: Session = Depends(get_db),

    current_user: dict = Depends(
        get_current_user
    ),
):

    try:

        # ====================================================
        # 0. PATIENT INPUT VALIDATION
        # ====================================================

        patient_name = validate_patient_name(
            patient_name
        )

        phone = validate_phone(
            phone
        )

        blood_group = validate_blood_group(
            blood_group
        )

        gender = validate_gender(
            gender
        )


        # ====================================================
        # 1. BASIC FILE VALIDATION
        # ====================================================

        original_filename = (
            image.filename or "xray.png"
        ).strip()

        if not original_filename:
            raise HTTPException(
                status_code=400,
                detail="Image filename is missing.",
            )


        # ====================================================
        # 2. FILE EXTENSION VALIDATION
        # ====================================================

        file_extension = Path(
            original_filename
        ).suffix.lower()

        allowed_extensions = {
            ".png",
            ".jpg",
            ".jpeg",
        }

        if (
            file_extension
            not in allowed_extensions
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Invalid file type. "
                    "Only PNG and JPEG "
                    "X-ray images are allowed."
                ),
            )


        # ====================================================
        # 3. CONTENT-TYPE VALIDATION
        # ====================================================

        allowed_content_types = {
            "image/png",
            "image/jpeg",
        }

        if (
            image.content_type
            not in allowed_content_types
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Invalid image content type. "
                    "Only PNG and JPEG images "
                    "are allowed."
                ),
            )


        # ====================================================
        # 4. READ UPLOADED FILE
        # ====================================================

        file_content = await image.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Uploaded image is empty."
                ),
            )


        # ====================================================
        # 5. MAXIMUM FILE SIZE
        # ====================================================

        max_file_size = (
            10 * 1024 * 1024
        )

        if (
            len(file_content)
            > max_file_size
        ):
            raise HTTPException(
                status_code=413,
                detail=(
                    "Uploaded image is too large. "
                    "Maximum size is 10 MB."
                ),
            )


        # ====================================================
        # 6. DECODE ACTUAL IMAGE
        # ====================================================

        image_array = np.frombuffer(
            file_content,
            dtype=np.uint8,
        )

        decoded_image = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR,
        )

        if decoded_image is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Uploaded file is not a valid "
                    "PNG or JPEG image."
                ),
            )


        # ====================================================
        # 7. IMAGE DIMENSION VALIDATION
        # ====================================================

        height, width = (
            decoded_image.shape[:2]
        )

        max_width = 8000
        max_height = 8000
        max_pixels = 40_000_000

        if width <= 0 or height <= 0:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Invalid image dimensions."
                ),
            )

        if (
            width > max_width
            or height > max_height
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Image dimensions are too large. "
                    "Maximum supported dimensions "
                    "are 8000 x 8000 pixels."
                ),
            )

        if (
            width * height
            > max_pixels
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Image resolution is too large. "
                    "Please upload a smaller "
                    "X-ray image."
                ),
            )


        # ====================================================
        # 8. GENERATE SAFE SERVER-SIDE FILENAME
        # ====================================================

        unique_filename = (
            f"xray_"
            f"{uuid.uuid4().hex}"
            f"{file_extension}"
        )

        file_path = (
            UPLOAD_DIR
            / unique_filename
        )

        engine = get_prediction_engine()

        # ====================================================
        # 9. SAVE VALIDATED IMAGE
        # ====================================================

        with open(
            file_path,
            "wb",
        ) as file:

            file.write(
                file_content
            )


        # ====================================================
        # 10. RUN X-RAY AI PREDICTION
        # ====================================================

        result = (
            engine.predict(
                file_path,
                opacity=0.4,
                threshold=0.0,
            )
        )

        disease = result["disease"]

        confidence = result[
            "confidence"
        ]


        # ====================================================
        # 11. GENERATE AI RECOMMENDATIONS
        # ====================================================

        recommendations = (
            ai_recommendation_service
            .generate_recommendations(
                disease=disease,
                age=age,
                gender=gender,
                symptoms=None,
            )
        )


        # ====================================================
        # 12. CREATE PATIENT
        # ====================================================

        patient = Patient(
            user_id=current_user["id"],

            name=patient_name,

            phone=phone,

            email_id=email_id,

            blood_group=blood_group,

            age=age,

            gender=gender,
        )

        db.add(patient)

        db.flush()


        # ====================================================
        # 13. GENERATE UNIQUE OUTPUT FILENAMES
        # ====================================================

        # Use unique filenames for each request to prevent
        # concurrent requests from overwriting each other's files.

        output_id = uuid.uuid4().hex

        original_image_path = (
            OUTPUT_DIR
            / f"{output_id}_original.png"
        )

        heatmap_path = (
            OUTPUT_DIR
            / f"{output_id}_heatmap.png"
        )

        overlay_path = (
            OUTPUT_DIR
            / f"{output_id}_overlay.png"
        )


        # ====================================================
        # 14. SAVE SCREENING RECORD
        # ====================================================

        screening = XRayScreening(

            patient_id=patient.id,

            image_filename=(
                original_filename
            ),

            disease=disease,

            confidence=confidence,

            class_probabilities=(
                result.get(
                    "class_probabilities",
                    {},
                )
            ),

            original_image_path=(
                str(
                    original_image_path
                )
            ),

            heatmap_path=(
                str(
                    heatmap_path
                )
            ),

            overlay_path=(
                str(
                    overlay_path
                )
            ),

            food_recommendations=(
                recommendations.get(
                    "food_recommendations",
                    [],
                )
            ),

            precautions=(
                recommendations.get(
                    "precautions",
                    [],
                )
            ),

            general_guidance=(
                recommendations.get(
                    "general_guidance",
                    [],
                )
            ),

            when_to_seek_medical_help=(
                recommendations.get(
                    "when_to_seek_medical_help",
                    [],
                )
            ),
        )

        db.add(screening)


        # ====================================================
        # 15. COMMIT DATABASE TRANSACTION
        # ====================================================

        db.commit()

        db.refresh(patient)

        db.refresh(screening)


        # ====================================================
        # 16. CONVERT GENERATED IMAGES TO BASE64
        # ====================================================

        original_base64 = (
            image_to_base64(
                result[
                    "original_image"
                ]
            )
        )

        heatmap_base64 = (
            image_to_base64(
                result[
                    "heatmap"
                ]
            )
        )

        overlay_base64 = (
            image_to_base64(
                result[
                    "overlay"
                ]
            )
        )


        # ====================================================
        # 17. RETURN RESPONSE
        # ====================================================

        return {

            "patient": {

                "name": patient.name,

                "phone": patient.phone,

                "email_id": patient.email_id,

                "blood_group": (
                    patient.blood_group
                ),

                "age": patient.age,

                "gender": patient.gender,
            },

            "prediction": {

                "disease": disease,

                "confidence": confidence,

                "class_probabilities": (
                    result[
                        "class_probabilities"
                    ]
                ),
            },

            "xray_images": {

                "original": (
                    "data:image/png;base64,"
                    f"{original_base64}"
                ),

                "heatmap": (
                    "data:image/png;base64,"
                    f"{heatmap_base64}"
                ),

                "overlay": (
                    "data:image/png;base64,"
                    f"{overlay_base64}"
                ),
            },

            "ai_recommendations": (
                recommendations
            ),

            "disclaimer": (
                "This result is an AI-based "
                "screening output for informational "
                "purposes only and is not a medical "
                "diagnosis. Consult a qualified "
                "healthcare professional for clinical "
                "evaluation and treatment."
            ),
        }


    # ========================================================
    # HTTP ERRORS
    # ========================================================

    except HTTPException:

        db.rollback()

        raise


    # ========================================================
    # UNEXPECTED ERRORS
    # ========================================================

    except Exception as error:

        # Roll back any unfinished database transaction.
        db.rollback()

        # Log the technical error and full traceback
        # only on the backend.
        logger.error(
            "Unexpected X-ray analysis error (%s)",
            type(error).__name__,
        )

        # Never expose internal exception details
        # to the frontend.
        raise HTTPException(
            status_code=500,
            detail=(
                "X-ray analysis failed. "
                "Please try again later."
            ),
        )