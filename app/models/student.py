from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from datetime import datetime

class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)

    # 🔍 Indexed for fast lookup
    pin_number = db.Column(db.String(20), nullable=False, index=True)

    full_name = db.Column(db.String(100), nullable=False)

    branch = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10), nullable=False)

    year = db.Column(db.Integer, nullable=True)

    faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=False
    )
    
    # AUTHENTICATION & STATUS FIELDS
    password_hash = db.Column(db.String(256), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    is_pending = db.Column(db.Boolean, default=False)
    is_registered = db.Column(db.Boolean, default=False)  # False = faculty pre-loaded placeholder, True = student has registered
    must_change_password = db.Column(db.Boolean, default=False)
    created_via = db.Column(db.String(20), default="faculty")  # "faculty" or "manual"
    
    # Optional profile fields (filled during registration or profile completion)
    email = db.Column(db.String(150), nullable=True)
    hod_name = db.Column(db.String(100), nullable=True)
    dob = db.Column(db.String(20), nullable=True)
    cgpa = db.Column(db.String(10), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # ⚡ Composite index (critical for uploads & login checks)
    __table_args__ = (
        db.Index("idx_student_pin_faculty", "pin_number", "faculty_id"),
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<Student {self.pin_number} - {self.full_name}>"
