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
    csrf.init_app(app)

    # ─── Register Blueprints ───
    from app.routes.auth_routes import auth_bp
    from app.routes.faculty_auth import faculty_auth_bp
    from app.routes.faculty_routes import faculty_bp
    from app.routes.student_auth import student_auth_bp
    from app.routes.central_dashboard_routes import central_dashboard_bp
    from app.routes.notification_routes import notification_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(faculty_auth_bp)
    app.register_blueprint(faculty_bp)
    app.register_blueprint(student_auth_bp)
    app.register_blueprint(central_dashboard_bp)
    app.register_blueprint(notification_bp)

    # Exempt notification API from CSRF (JSON-only endpoints)
    csrf.exempt(notification_bp)

    with app.app_context():
        # Import all models so SQLAlchemy knows about them
        from app.models.student import Student
        from app.models.faculty import Faculty
        from app.models.hod import HOD
        from app.models.audit_log import AuditLog
        from app.models.notification import Notification
        from app.models.cross_section_request import CrossSectionRequest

        db.create_all()

    return app
