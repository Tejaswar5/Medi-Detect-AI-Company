from collections.abc import Generator
from datetime import datetime, timedelta, timezone
from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from jose import jwt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base, get_db
from app.database.models import Patient, SymptomScreening, User
from app.main import app
from app.services.ai_recommendation import AIRecommendationService
from app.services.auth_service import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    hash_password,
    verify_password,
)
from app.routes import symptom as symptom_route
from app.routes import xray as xray_route
from app.ml.symptom.feature_engineering import (
    build_symptom_vocabulary,
    load_dataset,
    normalize_symptom,
)
from app.ml.symptom.predict import SymptomPredictionEngine
from app.ml.symptom.audit_dataset import build_audit_report
from app.ml.symptom.training_data import get_training_rows


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    test_session = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = test_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_health_endpoint(client: TestClient):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_readiness_endpoint(client: TestClient):
    response = client.get("/api/v1/ready")
    assert response.status_code == 200
    assert response.json()["status"] in {"ready", "degraded"}


def test_live_openapi_contract_exposes_all_application_routes(client: TestClient):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert {
        "/",
        "/api/v1/health",
        "/api/v1/ready",
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/symptom/predict",
        "/api/v1/xray/predict",
        "/api/v1/history/patients",
        "/api/v1/history/symptoms",
        "/api/v1/history/xray",
    }.issubset(paths)
    schemes = response.json()["components"]["securitySchemes"]
    assert schemes["HTTPBearer"]["scheme"] == "bearer"
    assert paths["/api/v1/symptom/predict"]["post"]["security"] == [
        {"HTTPBearer": []}
    ]


def test_password_hash_round_trip():
    hashed = hash_password("Test-Password-123")
    assert hashed != "Test-Password-123"
    assert verify_password("Test-Password-123", hashed)
    assert not verify_password("wrong-password", hashed)


def test_groq_service_without_key_has_safe_fallback(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    service = AIRecommendationService()
    result = service.generate_recommendations(
        disease="Example",
        age=30,
        gender="other",
        symptoms=["headache"],
    )
    assert set(result) == {
        "food_recommendations",
        "precautions",
        "general_guidance",
        "when_to_seek_medical_help",
    }


def test_symptom_prediction_authenticates_and_persists_screening(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
):
    registered = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": "screening@example.com",
            "password": "test-password-123",
        },
    )
    assert registered.status_code == 200, registered.text

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "screening@example.com",
            "password": "test-password-123",
        },
    )
    assert login.status_code == 200, login.text
    token = login.json()["access_token"]

    override = app.dependency_overrides[get_db]
    db_generator = override()
    db = next(db_generator)
    user = db.query(User).filter_by(email="screening@example.com").one()
    user_id = user.id
    db.close()

    class FakePredictionEngine:
        def match_symptoms(self, symptoms):
            matched = []
            unrecognized = []
            for symptom in symptoms:
                normalized = symptom.lower().replace("-", " ").strip()
                if normalized in {"headache", "fatigue"}:
                    matched.append(normalized)
                elif normalized:
                    unrecognized.append(symptom.strip())
            return {
                "matched_symptoms": matched,
                "unrecognized_symptoms": unrecognized,
            }

        def predict(self, symptoms, top_k=5):
            if symptoms == ["unknown symptom xyz"]:
                raise ValueError(
                    "No submitted symptoms matched the model vocabulary."
                )
            assert symptoms in (
                ["headache", "fatigue"],
                ["headache", "fatigue", "unlisted symptom"],
            )
            assert top_k == 5
            return [{
                "disease": "Example Condition",
                "confidence": 0.62,
                "organ_affected": "General",
                "system": "General",
                "recommended_tests": "Clinical assessment",
            }] + [
                {
                    "disease": f"Alternative {index}",
                    "confidence": 0.1 / index,
                    "organ_affected": "General",
                    "system": "General",
                    "recommended_tests": "Clinical assessment",
                }
                for index in range(1, 5)
            ]

    monkeypatch.setattr(symptom_route, "get_prediction_engine", FakePredictionEngine)
    monkeypatch.setattr(
        symptom_route.ai_recommendation_service,
        "generate_recommendations",
        lambda **kwargs: {
            "food_recommendations": [],
            "precautions": [],
            "general_guidance": ["Seek a qualified medical assessment."],
            "when_to_seek_medical_help": [],
        },
    )
    response = client.post(
        "/api/v1/symptom/predict",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "patient_name": "Test Patient",
            "phone": "+12345678901",
            "email_id": "patient@example.com",
            "blood_group": "O+",
            "age": 32,
            "gender": "Other",
            "symptoms": ["headache", "fatigue"],
        },
    )

    assert response.status_code == 200, response.text
    result = response.json()
    assert result["prediction"]["disease"] == "Example Condition"
    assert len(result["top_candidates"]) == 5
    assert result["matched_symptoms"] == ["headache", "fatigue"]
    assert result["unrecognized_symptoms"] == []
    assert "not a clinical probability" in result["score_interpretation"]
    assert "cannot assess emergencies" in result["emergency_guidance"]
    assert "not a medical diagnosis" in result["disclaimer"]

    db_generator = override()
    db = next(db_generator)
    saved_patient = db.query(Patient).filter_by(user_id=user_id).one()
    saved_screening = db.query(SymptomScreening).filter_by(
        patient_id=saved_patient.id
    ).one()
    assert saved_screening.symptoms == ["headache", "fatigue"]
    assert saved_screening.disease == "Example Condition"
    second_user = User(
        full_name="Other User",
        email="other-user@example.com",
        password_hash=hash_password("test-password-456"),
    )
    db.add(second_user)
    db.commit()
    db.refresh(second_user)
    second_user_id = second_user.id
    second_user_email = second_user.email
    db.close()

    headers = {"Authorization": f"Bearer {token}"}
    for path, key, expected_count in (
        ("/api/v1/history/patients", "patients", 1),
        ("/api/v1/history/symptoms", "screenings", 1),
        ("/api/v1/history/xray", "screenings", 0),
    ):
        history = client.get(path, headers=headers)
        assert history.status_code == 200, history.text
        assert history.json()["count"] == expected_count
        assert history.json()["total_count"] == expected_count
        assert len(history.json()[key]) == expected_count

    other_token = create_access_token(second_user_id, second_user_email)
    other_history = client.get(
        "/api/v1/history/patients",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert other_history.status_code == 200
    assert other_history.json()["count"] == 0
    assert other_history.json()["total_count"] == 0

    unknown_response = client.post(
        "/api/v1/symptom/predict",
        headers=headers,
        json={
            "patient_name": "Test Patient",
            "phone": "+12345678901",
            "email_id": "patient@example.com",
            "blood_group": "O+",
            "age": 32,
            "gender": "Other",
            "symptoms": ["unknown symptom xyz"],
        },
    )
    assert unknown_response.status_code == 422
    assert "matched the model vocabulary" in unknown_response.json()["detail"]

    partial_match_response = client.post(
        "/api/v1/symptom/predict",
        headers=headers,
        json={
            "patient_name": "Test Patient",
            "phone": "+12345678901",
            "email_id": "patient@example.com",
            "blood_group": "O+",
            "age": 32,
            "gender": "Other",
            "symptoms": ["headache", "fatigue", "unlisted symptom"],
        },
    )
    assert partial_match_response.status_code == 200
    assert partial_match_response.json()["matched_symptoms"] == [
        "headache",
        "fatigue",
    ]
    assert partial_match_response.json()["unrecognized_symptoms"] == [
        "unlisted symptom"
    ]


def test_missing_symptom_artifacts_report_actionable_unavailable_error(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
):
    from fastapi import HTTPException

    monkeypatch.setattr(symptom_route, "prediction_engine", None)
    monkeypatch.setattr(symptom_route, "RF_MODEL_PATH", tmp_path / "rf.joblib")
    monkeypatch.setattr(symptom_route, "XGB_MODEL_PATH", tmp_path / "xgb.joblib")

    with pytest.raises(HTTPException) as error:
        symptom_route.get_prediction_engine()

    assert error.value.status_code == 503
    assert "model artifacts are missing" in error.value.detail


def test_symptom_prediction_rejects_missing_bearer_token(client: TestClient):
    response = client.post(
        "/api/v1/symptom/predict",
        json={
            "patient_name": "Test Patient",
            "phone": "+12345678901",
            "email_id": "patient@example.com",
            "blood_group": "O+",
            "age": 32,
            "gender": "Other",
            "symptoms": ["headache"],
        },
    )
    assert response.status_code == 401


def test_protected_history_rejects_invalid_and_expired_tokens(client: TestClient):
    expired = jwt.encode(
        {
            "sub": "999",
            "email": "expired@example.com",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    for token in ("not-a-jwt", expired):
        response = client.get(
            "/api/v1/history/patients",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 401


def test_symptom_feature_vector_normalizes_to_dataset_vocabulary():
    dataset = load_dataset()
    engine = SymptomPredictionEngine.__new__(SymptomPredictionEngine)
    engine.vocabulary = build_symptom_vocabulary(dataset)

    features = engine.create_feature_vector(["Fatigue", "pale-skin"])
    assert features.shape == (1, 1399)
    assert int(features.to_numpy().sum()) == 2
    assert normalize_symptom(None) == ""
    assert normalize_symptom(" Shortness-of-Breath! ") == "shortness of breath"
    assert engine.create_feature_vector(["unknown symptom xyz"]).to_numpy().sum() == 0
    with pytest.raises(ValueError, match="matched the model vocabulary"):
        engine.predict(["unknown symptom xyz"])
    coverage = engine.match_symptoms(
        ["Fatigue", "pale-skin", "mystery symptom", "MYSTERY-SYMPTOM", None]
    )
    assert coverage == {
        "matched_symptoms": ["fatigue", "pale skin"],
        "unrecognized_symptoms": ["mystery symptom"],
    }


def test_dataset_audit_reports_issues_without_dropping_source_rows():
    report, cleaned = build_audit_report()

    assert report["dataset"]["rows"] == 644
    assert report["dataset"]["unique_disease_labels"] == 611
    assert report["dataset"]["rows_in_singleton_classes"] == 581
    assert report["dataset"]["exact_duplicate_rows"] == 0
    assert len(report["dataset"]["symptom_count_mismatches"]) == 4
    assert len(
        report["dataset"]["identical_symptom_profiles_with_multiple_labels"]
    ) == 3
    assert len(cleaned) == report["dataset"]["rows"]
    assert "symptoms_normalized" in cleaned
    assert "audit_flags" in cleaned


def test_training_refuses_unpartitioned_disease_profile_dataset():
    with pytest.raises(ValueError, match="patient-grouped train/validation/test"):
        get_training_rows(load_dataset())


def test_training_data_rejects_patient_overlap_between_splits():
    import pandas as pd

    df = pd.DataFrame(
        [
            {"patient_id": "p1", "split": "train", "disease": "A"},
            {"patient_id": "p1", "split": "validation", "disease": "A"},
            {"patient_id": "p2", "split": "test", "disease": "A"},
        ]
    )
    with pytest.raises(ValueError, match="Patient leakage"):
        get_training_rows(df)


def test_model_compatibility_rejects_label_order_mismatch():
    class Model:
        n_features_in_ = 2
        feature_names_in_ = ["fever", "cough"]
        classes_ = [0, 1]

    class Encoder:
        classes_ = ["Condition A", "Condition B"]

    engine = SymptomPredictionEngine.__new__(SymptomPredictionEngine)
    engine.vocabulary = ["fever", "cough"]
    engine.rf_artifact = {"vocabulary": ["fever", "cough"]}
    engine.xgb_artifact = {"vocabulary": ["fever", "cough"]}
    engine.rf_encoder = Encoder()
    engine.xgb_encoder = Encoder()
    engine.rf_model = Model()
    engine.xgb_model = Model()
    engine._validate_model_compatibility()

    engine.xgb_encoder.classes_ = ["Condition B", "Condition A"]
    with pytest.raises(RuntimeError, match="different disease-label ordering"):
        engine._validate_model_compatibility()


def test_xray_upload_reports_missing_checkpoint_without_saving_upload(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
):
    from app.ml.xray import xray_predict

    checkpoint = tmp_path / "missing-checkpoint.pth"
    upload_directory = tmp_path / "uploads"
    monkeypatch.setattr(xray_predict, "MODEL_PATH", checkpoint)
    monkeypatch.setattr(xray_route, "prediction_engine", None)
    monkeypatch.setattr(xray_route, "UPLOAD_DIR", upload_directory)
    token = create_access_token(98765, "synthetic@example.com")

    from PIL import Image

    content = BytesIO()
    Image.new("RGB", (32, 32), color="black").save(content, format="PNG")
    response = client.post(
        "/api/v1/xray/predict",
        headers={"Authorization": f"Bearer {token}"},
        data={
            "patient_name": "Synthetic Patient",
            "phone": "+12345678901",
            "email_id": "synthetic@example.com",
            "blood_group": "O+",
            "age": "30",
            "gender": "Other",
        },
        files={"image": ("synthetic.png", content.getvalue(), "image/png")},
    )

    assert response.status_code == 503
    assert "checkpoint is missing" in response.json()["detail"]
    assert not upload_directory.exists()
