import os
import secrets

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    # ---------------- SECURITY ----------------
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    WTF_CSRF_SECRET_KEY = os.environ.get("WTF_CSRF_SECRET_KEY") or secrets.token_hex(32)

    # ---------------- DATABASE ----------------
    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" + os.path.join(BASE_DIR, "instance", "fms.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ---------------- UPLOAD SAFETY ----------------
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    UPLOAD_EXTENSIONS = [".csv", ".xls", ".xlsx"]
