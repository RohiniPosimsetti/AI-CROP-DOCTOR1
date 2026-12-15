import os
from pathlib import Path
from datetime import timedelta
import secrets

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0").strip().lower() in {
        "1",
        "true",
        "yes",
    }
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)
    SESSION_REFRESH_EACH_REQUEST = True
    DEBUG = os.getenv("FLASK_DEBUG", "0").strip().lower() in {"1", "true", "yes"}
    MAX_IMAGE_SIZE_BYTES = 10 * 1024 * 1024
    MAX_CONTENT_LENGTH = MAX_IMAGE_SIZE_BYTES + 64 * 1024
    MAX_IMAGE_PIXELS = 25_000_000
    CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.60"))
    MODEL_PATH = Path(os.getenv("MODEL_PATH", str(BASE_DIR / "model" / "crop_model.keras")))
    CLASS_NAMES_PATH = Path(
        os.getenv("CLASS_NAMES_PATH", str(BASE_DIR / "model" / "class_names.json"))
    )
    UPLOAD_FOLDER = Path(os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "instance" / "uploads")))
    DATABASE_PATH = Path(
        os.getenv("DATABASE_PATH", str(BASE_DIR / "instance" / "crop_doctor.sqlite3"))
    )
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    GOOGLE_TTS_VOICE = os.getenv(
        "GOOGLE_TTS_VOICE",
        "te-IN-Chirp3-HD-Kore",
    )
