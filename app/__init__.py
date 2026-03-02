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
    from app.routes.attendance_routes import attendance_bp
    from app.routes.assignment_routes import assign_bp
    from app.routes.discussion_routes import discussion_bp
    from app.routes.progress_routes import progress_bp
    from app.routes.faculty_assist_routes import faculty_assist_bp
    from app.routes.exam_routes import exam_bp
    from app.routes.resource_routes import resource_bp
    from app.routes.event_routes import event_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(faculty_auth_bp)
    app.register_blueprint(faculty_bp)
    app.register_blueprint(student_auth_bp)
    app.register_blueprint(central_dashboard_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(assign_bp)
    app.register_blueprint(discussion_bp)
    app.register_blueprint(progress_bp)
    app.register_blueprint(faculty_assist_bp)
    app.register_blueprint(exam_bp)
    app.register_blueprint(resource_bp)
    app.register_blueprint(event_bp)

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
        from app.models.attendance import AttendanceRecord
        from app.models.assignment import Assignment, AssignmentSubmission
        from app.models.discussion import DiscussionTopic, DiscussionMessage
        from app.models.faculty_assist import FacultyTask
        from app.models.exam import Exam
        from app.models.resource import Resource
        from app.models.event import Event

        db.create_all()

    return app
