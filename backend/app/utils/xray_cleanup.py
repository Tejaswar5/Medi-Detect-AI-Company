from pathlib import Path
from datetime import datetime, timedelta, timezone
import logging
import os


logger = logging.getLogger(__name__)


BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = (
    BASE_DIR
    / "data"
    / "xray"
    / "uploads"
)

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "xray"
    / "artifacts"
    / "api_results"
)


# Files older than this are eligible for cleanup.
X_RAY_FILE_TTL_HOURS = int(
    os.getenv(
        "XRAY_FILE_TTL_HOURS",
        "24"
    )
)


def cleanup_old_xray_files() -> None:
    """
    Remove temporary X-ray upload and generated result files
    older than the configured TTL.

    This function intentionally operates ONLY on:
      - data/xray/uploads
      - data/xray/artifacts/api_results

    It never touches the ML dataset directories.
    """

    cutoff_time = (
        datetime.now(timezone.utc)
        - timedelta(hours=X_RAY_FILE_TTL_HOURS)
    )

    directories = [
        UPLOAD_DIR,
        OUTPUT_DIR,
    ]

    for directory in directories:

        if not directory.exists():
            continue

        for file_path in directory.iterdir():

            if not file_path.is_file():
                continue

            try:
                modified_time = datetime.fromtimestamp(
                    file_path.stat().st_mtime,
                    tz=timezone.utc
                )

                if modified_time < cutoff_time:
                    file_path.unlink()

                    logger.info(
                        "Removed expired X-ray temporary file: %s",
                        file_path.name
                    )

            except FileNotFoundError:
                # Another cleanup process may have already
                # removed the file.
                continue

            except Exception:
                logger.exception(
                    "Failed to remove expired X-ray temporary file."
                )