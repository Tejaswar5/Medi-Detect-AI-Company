from pydantic import BaseModel, Field
from typing import Dict, List


class XRayPatientInformation(BaseModel):
    name: str
    phone: str
    email_id: str
    blood_group: str
    age: int
    gender: str


class XRayPrediction(BaseModel):
    disease: str
    confidence: float
    class_probabilities: Dict[str, float]


class XRayImages(BaseModel):
    original: str
    heatmap: str
    overlay: str


class XRayAIRecommendations(BaseModel):
    food_recommendations: List[str]
    precautions: List[str]
    general_guidance: List[str]
    when_to_seek_medical_help: List[str]


class XRayPredictionResponse(BaseModel):
    patient: XRayPatientInformation
    prediction: XRayPrediction
    xray_images: XRayImages
    ai_recommendations: XRayAIRecommendations
    disclaimer: str