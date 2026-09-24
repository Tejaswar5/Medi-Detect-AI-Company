from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import relationship

from app.database.connection import Base


# ============================================================
# USER
# ============================================================

class User(Base):
    __tablename__ = "users"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    full_name = Column(
        String(150),
        nullable=False,
    )

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    password_hash = Column(
        String(255),
        nullable=False,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    patients = relationship(
        "Patient",
        back_populates="user",
        cascade="all, delete-orphan",
    )


# ============================================================
# PATIENT
# ============================================================

class Patient(Base):
    __tablename__ = "patients"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    # --------------------------------------------------------
    # USER OWNERSHIP
    # --------------------------------------------------------

    user_id = Column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )

    name = Column(
        String(150),
        nullable=False,
    )

    phone = Column(
        String(30),
        nullable=False,
    )

    email_id = Column(
        String(255),
        nullable=False,
    )

    blood_group = Column(
        String(10),
        nullable=False,
    )

    age = Column(
        Integer,
        nullable=False,
    )

    gender = Column(
        String(30),
        nullable=False,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationships

    user = relationship(
        "User",
        back_populates="patients",
    )

    symptom_screenings = relationship(
        "SymptomScreening",
        back_populates="patient",
        cascade="all, delete-orphan",
    )

    xray_screenings = relationship(
        "XRayScreening",
        back_populates="patient",
        cascade="all, delete-orphan",
    )


# ============================================================
# SYMPTOM SCREENING
# ============================================================

class SymptomScreening(Base):
    __tablename__ = "symptom_screenings"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    patient_id = Column(
        BigInteger,
        ForeignKey("patients.id"),
        nullable=False,
    )

    symptoms = Column(
        JSON,
        nullable=False,
    )

    disease = Column(
        String(255),
        nullable=False,
    )

    confidence = Column(
        Float,
        nullable=False,
    )

    stage = Column(
        String(100),
        nullable=False,
    )

    organ_affected = Column(
        String(255),
        nullable=True,
    )

    system = Column(
        String(255),
        nullable=True,
    )

    recommended_tests = Column(
        Text,
        nullable=True,
    )

    food_recommendations = Column(
        JSON,
        nullable=True,
    )

    precautions = Column(
        JSON,
        nullable=True,
    )

    general_guidance = Column(
        JSON,
        nullable=True,
    )

    when_to_seek_medical_help = Column(
        JSON,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationship

    patient = relationship(
        "Patient",
        back_populates="symptom_screenings",
    )


# ============================================================
# X-RAY SCREENING
# ============================================================

class XRayScreening(Base):
    __tablename__ = "xray_screenings"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    patient_id = Column(
        BigInteger,
        ForeignKey("patients.id"),
        nullable=False,
    )

    image_filename = Column(
        String(255),
        nullable=False,
    )

    disease = Column(
        String(255),
        nullable=False,
    )

    confidence = Column(
        Float,
        nullable=False,
    )

    class_probabilities = Column(
        JSON,
        nullable=True,
    )

    original_image_path = Column(
        Text,
        nullable=True,
    )

    heatmap_path = Column(
        Text,
        nullable=True,
    )

    overlay_path = Column(
        Text,
        nullable=True,
    )

    food_recommendations = Column(
        JSON,
        nullable=True,
    )

    precautions = Column(
        JSON,
        nullable=True,
    )

    general_guidance = Column(
        JSON,
        nullable=True,
    )

    when_to_seek_medical_help = Column(
        JSON,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationship

    patient = relationship(
        "Patient",
        back_populates="xray_screenings",
    )