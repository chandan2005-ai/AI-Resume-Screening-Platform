"""Application configuration loaded from backend/.env.

The normal local setup uses the individual DB_* settings. DATABASE_URL is
kept as an optional override for advanced deployments.
"""

import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import quote

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env", override=False)


def _database_uri():
    """Build a SQLAlchemy URI safely, including passwords with URL symbols."""
    explicit_url = os.getenv("DATABASE_URL", "").strip()
    if explicit_url:
        return explicit_url

    driver = os.getenv("DB_DRIVER", "mysql+pymysql").strip().lower()
    if driver == "mysql":
        driver = "mysql+pymysql"

    if driver == "sqlite":
        sqlite_path = Path(os.getenv("DB_SQLITE_PATH", "instance/talentmatch.db"))
        if not sqlite_path.is_absolute():
            sqlite_path = BACKEND_DIR / sqlite_path
        sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{sqlite_path.resolve().as_posix()}"

    if driver != "mysql+pymysql":
        raise ValueError(
            "Unsupported DB_DRIVER. Use 'mysql+pymysql' (or 'mysql') or 'sqlite'."
        )

    host = os.getenv("DB_HOST", "127.0.0.1").strip() or "127.0.0.1"
    port_text = os.getenv("DB_PORT", "3306").strip() or "3306"
    try:
        port = int(port_text)
    except ValueError as exc:
        raise ValueError("DB_PORT must be a valid port number, usually 3306.") from exc
    if not 1 <= port <= 65535:
        raise ValueError("DB_PORT must be between 1 and 65535.")

    user = os.getenv("DB_USER", "talentmatch_app")
    password = os.getenv("DB_PASSWORD", "")
    database = os.getenv("DB_NAME", "talentmatch").strip()
    if not user:
        raise ValueError("DB_USER cannot be blank. Enter your MySQL username in backend/.env.")
    if not database:
        raise ValueError("DB_NAME cannot be blank. Enter your MySQL database name in backend/.env.")

    return (
        f"{driver}://{quote(user, safe='')}:{quote(password, safe='')}"
        f"@{host}:{port}/{quote(database, safe='')}?charset=utf8mb4"
    )


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "development-only-change-me-too")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        hours=max(1, int(os.getenv("JWT_ACCESS_TOKEN_HOURS", "8")))
    )
    SQLALCHEMY_DATABASE_URI = _database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    UPLOAD_FOLDER = os.path.abspath(
        os.getenv("UPLOAD_FOLDER", str(BACKEND_DIR / "uploads"))
    )
    # Allow multipart boundaries/headers in addition to the 5 MiB resume file.
    MAX_RESUME_BYTES = 5 * 1024 * 1024
    MAX_CONTENT_LENGTH = MAX_RESUME_BYTES + 128 * 1024
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://127.0.0.1:5173").split(",")
        if origin.strip()
    ]
    JSON_SORT_KEYS = False
