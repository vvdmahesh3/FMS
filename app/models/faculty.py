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

    hod_name = db.Column(db.String(100), nullable=False)
    total_students = db.Column(db.Integer, nullable=False)

    password_hash = db.Column(db.String(256), nullable=False)

    approved = db.Column(db.Boolean, default=False)
    approved_at = db.Column(db.DateTime)
    approved_by = db.Column(db.String(100))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('department', 'section', name='unique_section_per_dept'),
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)