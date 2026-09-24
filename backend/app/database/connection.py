import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# ============================================================
# PROJECT PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

CA_CERT_PATH = (
    BASE_DIR / "certs" / "isrgrootx1.pem"
)


# ============================================================
# TIDB CONFIGURATION
# ============================================================

TIDB_HOST = os.getenv("TIDB_HOST")
TIDB_PORT = os.getenv("TIDB_PORT", "4000")
TIDB_USER = os.getenv("TIDB_USER")
TIDB_PASSWORD = os.getenv("TIDB_PASSWORD")
TIDB_DATABASE = os.getenv("TIDB_DATABASE", "test")


if not TIDB_HOST:
    raise ValueError("TIDB_HOST environment variable is not set.")

if not TIDB_USER:
    raise ValueError("TIDB_USER environment variable is not set.")

if not TIDB_PASSWORD:
    raise ValueError(
        "TIDB_PASSWORD environment variable is not set."
    )


# ============================================================
# DATABASE URL
# ============================================================

DATABASE_URL = (
    f"mysql+pymysql://"
    f"{TIDB_USER}:{TIDB_PASSWORD}"
    f"@{TIDB_HOST}:{TIDB_PORT}"
    f"/{TIDB_DATABASE}"
)


# ============================================================
# DATABASE ENGINE
# ============================================================

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "ssl": {
            "ca": str(CA_CERT_PATH)
        }
    },
    pool_pre_ping=True,
    pool_recycle=300,
)


# ============================================================
# SESSION
# ============================================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# ============================================================
# BASE MODEL
# ============================================================

Base = declarative_base()


# ============================================================
# DATABASE DEPENDENCY
# ============================================================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()