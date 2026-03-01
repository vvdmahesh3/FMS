# app/models/faculty.py

from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class Faculty(db.Model):
    __tablename__ = "faculties"

    id = db.Column(db.Integer, primary_key=True)

    faculty_id = db.Column(db.String(50), unique=True, nullable=False, index=True)

    full_name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10), nullable=False)
    year = db.Column(db.Integer, nullable=True)

    hod_name = db.Column(db.String(100), nullable=False)
    total_students = db.Column(db.Integer, nullable=False)

    password_hash = db.Column(db.String(256), nullable=False)

    # Approval workflow
    approved = db.Column(db.Boolean, default=False)
    approved_at = db.Column(db.DateTime)
    approved_by = db.Column(db.String(100))

    # Track if student data has been uploaded
    has_uploaded_students = db.Column(db.Boolean, default=False)
    last_upload_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('department', 'section', name='unique_section_per_dept'),
    )

    # Relationships
    students = db.relationship('Student', backref='faculty', lazy='dynamic',
                               foreign_keys='Student.faculty_id',
                               primaryjoin='Faculty.faculty_id == Student.faculty_id')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_student_count(self):
        """Actual uploaded/registered student count."""
        from app.models.student import Student
        return Student.query.filter_by(faculty_id=self.faculty_id, is_active=True).count()

    def get_pending_count(self):
        """Count of pending manual registrations."""
        from app.models.student import Student
        return Student.query.filter_by(faculty_id=self.faculty_id, is_pending=True).count()

    def __repr__(self):
        return f"<Faculty {self.faculty_id} - {self.full_name}>"