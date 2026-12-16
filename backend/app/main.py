from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from app.utils.xray_cleanup import cleanup_old_xray_files
from app.config import get_env, validate_startup_config
from app.database.connection import Base, engine

# Import models so SQLAlchemy registers them before create_all.
from app.database import models as _database_models  # noqa: F401


# ---------------------------------------------------------
# Rate limiting
# ---------------------------------------------------------

limiter = Limiter(
    key_func=get_remote_address
)

STARTUP_CONFIG = validate_startup_config()


# ---------------------------------------------------------
# Application
# ---------------------------------------------------------

app = FastAPI(
    title="MediDetect AI",
    description="AI Healthcare System for Early Disease Screening",
    version="1.0.0"
)
# Clean expired temporary X-ray files when the API starts.
cleanup_old_xray_files()


@app.on_event("startup")
def initialize_database():
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        # Health/readiness endpoints remain available; database failures are
        # reported explicitly rather than crashing unrelated API startup.
        app.state.database_ready = False
    else:
        app.state.database_ready = True

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


# ---------------------------------------------------------
# CORS
# ---------------------------------------------------------

frontend_origins_raw = get_env(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173"
)

frontend_origins = [
    origin.strip()
    for origin in frontend_origins_raw.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# Basic routes
# ---------------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "MediDetect AI API is running"
    }


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "service": "MediDetect AI"
    }


@app.get("/api/v1/ready")
def readiness_check():
    return {
        "status": "ready" if getattr(app.state, "database_ready", False) else "degraded",
        "database": "connected" if getattr(app.state, "database_ready", False) else "unavailable",
        "ai_assistant": "configured" if STARTUP_CONFIG["groq_configured"] else "optional-service-unavailable",
    }


# ---------------------------------------------------------
# API routers
# ---------------------------------------------------------

from app.routes.symptom import router as symptom_router
from app.routes.xray import router as xray_router
from app.routes.history import router as history_router
from app.routes.auth import router as auth_router

app.include_router(symptom_router)
app.include_router(xray_router)
app.include_router(history_router)
app.include_router(auth_router)