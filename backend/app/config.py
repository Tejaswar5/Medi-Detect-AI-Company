import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE)


def get_env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    return value.strip()


def validate_startup_config() -> dict:
    environment = get_env("ENVIRONMENT", "development")
    jwt_secret = get_env("MEDIDETECT_JWT_SECRET")
    if environment.lower() == "production" and (
        not jwt_secret or jwt_secret.startswith("development-only")
    ):
        raise RuntimeError(
            "MEDIDETECT_JWT_SECRET must be configured with a strong secret in production."
        )

    tidb_host = get_env("TIDB_HOST")
    tidb_user = get_env("TIDB_USER")
    tidb_password = get_env("TIDB_PASSWORD")
    database_url = get_env("DATABASE_URL")

    if not database_url and (tidb_host or tidb_user or tidb_password):
        missing = [
            name
            for name, value in (
                ("TIDB_HOST", tidb_host),
                ("TIDB_USER", tidb_user),
                ("TIDB_PASSWORD", tidb_password),
            )
            if not value
        ]
        if missing:
            raise RuntimeError(
                "Incomplete TiDB configuration; missing: " + ", ".join(missing)
            )

    return {
        "environment": environment,
        "jwt_secret": jwt_secret or "development-only-secret-change-in-production",
        "groq_configured": bool(get_env("GROQ_API_KEY")),
    }
