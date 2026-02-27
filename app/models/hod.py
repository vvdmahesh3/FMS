from app import db
from datetime import datetime

class HOD(db.Model):
    __tablename__ = "hods"

    id = db.Column(db.Integer, primary_key=True)

    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)

    department = db.Column(db.String(150), nullable=False)
    batch_range = db.Column(db.String(50), nullable=False)

    sections_count = db.Column(db.Integer, nullable=False)

    email = db.Column(db.String(150), nullable=True)
    total_students = db.Column(db.Integer, nullable=True)
    total_faculties = db.Column(db.Integer, nullable=True)

    access_code = db.Column(db.String(50), unique=True, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<HOD {self.department} - {self.access_code}>"
