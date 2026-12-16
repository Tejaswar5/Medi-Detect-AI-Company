from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import get_env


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

TIDB_HOST = get_env("TIDB_HOST")
TIDB_PORT = get_env("TIDB_PORT", "4000")
TIDB_USER = get_env("TIDB_USER")
TIDB_PASSWORD = get_env("TIDB_PASSWORD")
TIDB_DATABASE = get_env("TIDB_DATABASE", "test")
DATABASE_URL = get_env("DATABASE_URL")


# ============================================================
# DATABASE URL
# ============================================================

if not DATABASE_URL:
    if TIDB_HOST and TIDB_USER and TIDB_PASSWORD:
        DATABASE_URL = (
            f"mysql+pymysql://{TIDB_USER}:{TIDB_PASSWORD}"
            f"@{TIDB_HOST}:{TIDB_PORT}/{TIDB_DATABASE}"
        )
    else:
        sqlite_path = BASE_DIR / "data" / "medidetect.db"
        sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        DATABASE_URL = f"sqlite:///{sqlite_path}"


# ============================================================
# DATABASE ENGINE
# ============================================================

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"ssl": {"ca": str(CA_CERT_PATH)}},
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