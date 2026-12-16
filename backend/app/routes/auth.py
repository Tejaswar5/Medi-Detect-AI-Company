import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database.connection import get_db
from app.database.models import User
from app.schemas.auth import (
    RegisterRequest,
    RegisterResponse,
    LoginRequest,
    LoginResponse,
)
from app.services.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
)


# ============================================================
# RATE LIMITER
# ============================================================

limiter = Limiter(
    key_func=get_remote_address
)
logger = logging.getLogger(__name__)


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


# ============================================================
# REGISTER
# ============================================================

@router.post(
    "/register",
    response_model=RegisterResponse
)
@limiter.limit("5/minute")
def register_user(
    request: Request,
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    try:

        existing_user = (
            db.query(User)
            .filter(User.email == data.email)
            .first()
        )

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email is already registered."
            )

        password_hash = hash_password(
            data.password
        )

        user = User(
            full_name=data.full_name,
            email=data.email,
            password_hash=password_hash
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return {
            "message": "Registration successful.",
            "user_id": user.id,
            "full_name": user.full_name,
            "email": user.email
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()
        logger.error(
            "User registration failed (%s)",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Registration failed. Please try again later."
        )


# ============================================================
# LOGIN
# ============================================================

@router.post(
    "/login",
    response_model=LoginResponse
)
@limiter.limit("5/minute")
def login_user(
    request: Request,
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    try:

        user = (
            db.query(User)
            .filter(User.email == data.email)
            .first()
        )

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password."
            )

        password_valid = verify_password(
            data.password,
            user.password_hash
        )

        if not password_valid:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password."
            )

        access_token = create_access_token(
            user_id=user.id,
            email=user.email
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email
            }
        }

    except HTTPException:
        raise

    except Exception as error:
        logger.error(
            "User login failed (%s)",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Login failed. Please try again later."
        )