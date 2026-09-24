import os

from dotenv import load_dotenv

# Load environment variables before importing application services
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from app.utils.xray_cleanup import cleanup_old_xray_files


# ---------------------------------------------------------
# Rate limiting
# ---------------------------------------------------------

limiter = Limiter(
    key_func=get_remote_address
)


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

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


# ---------------------------------------------------------
# CORS
# ---------------------------------------------------------

frontend_origins_raw = os.getenv(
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