import os
import secrets

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    # ---------------- SECURITY ----------------
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    WTF_CSRF_SECRET_KEY = os.environ.get("WTF_CSRF_SECRET_KEY") or secrets.token_hex(32)

    # ---------------- DATABASE ----------------
    # Production: reads DATABASE_URL from environment (PostgreSQL on Render/Railway/Heroku)
    # Local dev:  falls back to SQLite
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL",
        "sqlite:///" + os.path.join(BASE_DIR, "instance", "fms.db")
    )
    # Heroku/Render use "postgres://" but SQLAlchemy needs "postgresql://"
    if SQLALCHEMY_DATABASE_URI and SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ---------------- THREADING SAFETY ----------------
    # Equivalent of sqlite3.connect("fms.db", check_same_thread=False)
    # Fixes SQLite threading issues when using Waitress/gunicorn (multi-threaded)
    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {"check_same_thread": False},
        "pool_pre_ping": True,
    } if SQLALCHEMY_DATABASE_URI and SQLALCHEMY_DATABASE_URI.startswith("sqlite") else {
        "pool_pre_ping": True,
    }

    # ---------------- UPLOAD SAFETY ----------------
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    UPLOAD_EXTENSIONS = [".csv", ".xls", ".xlsx"]
