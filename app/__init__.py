from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from config import Config

db = SQLAlchemy()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    csrf.init_app(app)  # ✅ REQUIRED

    # ---------------- BLUEPRINTS ----------------
    from app.routes.auth_routes import auth_bp
    from app.routes.faculty_auth import faculty_auth_bp
    from app.routes.faculty_routes import faculty_bp
    from app.routes.student_auth import student_auth_bp
    from app.routes.central_dashboard_routes import central_dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(faculty_auth_bp)
    app.register_blueprint(faculty_bp)
    app.register_blueprint(student_auth_bp)
    app.register_blueprint(central_dashboard_bp)

    with app.app_context():
        db.create_all()

    return app
