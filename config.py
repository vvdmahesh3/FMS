import os
import secrets

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

def _build_engine_options(uri):
    if uri and uri.startswith("sqlite"):
        return {
            "connect_args": {"check_same_thread": False},
            "pool_pre_ping": True,
        }
    
    # PostgreSQL production pool settings
    options = {
        "pool_pre_ping": True,
        "pool_size": 10,          # persistent connections per worker
        "max_overflow": 20,       # extra connections under load
        "pool_timeout": 30,       # seconds to wait for a connection
        "pool_recycle": 1800,     # recycle connections every 30 min (avoids stale conns)
    }
    
    return options

class Config:
    # ---------------- SECURITY ----------------
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    WTF_CSRF_SECRET_KEY = os.environ.get("WTF_CSRF_SECRET_KEY") or secrets.token_hex(32)

    # ---------------- DATABASE (PostgreSQL) ----------------
    # PRIMARY: PostgreSQL via DATABASE_URL (required for production)
    # FALLBACK: SQLite only for quick local testing (not recommended)
    # Ensure instance folder exists for SQLite fallback
    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
    os.makedirs(INSTANCE_DIR, exist_ok=True)

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL",
        "sqlite:///" + os.path.join(INSTANCE_DIR, "fms.db")
    )

    # Heroku/Render use "postgres://" but SQLAlchemy 2.x requires "postgresql://"
    if SQLALCHEMY_DATABASE_URI and SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)

    # Force SSL for Render PostgreSQL databases
    if SQLALCHEMY_DATABASE_URI and "render.com" in SQLALCHEMY_DATABASE_URI and "sslmode" not in SQLALCHEMY_DATABASE_URI:
        if "?" in SQLALCHEMY_DATABASE_URI:
            SQLALCHEMY_DATABASE_URI += "&sslmode=require"
        else:
            SQLALCHEMY_DATABASE_URI += "?sslmode=require"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ---------------- ENGINE OPTIONS ----------------
    SQLALCHEMY_ENGINE_OPTIONS = _build_engine_options(SQLALCHEMY_DATABASE_URI)

    # ---------------- UPLOAD SAFETY ----------------
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    UPLOAD_EXTENSIONS = [".csv", ".xls", ".xlsx"]
