from datetime import datetime, date, time

from app import db


class Exam(db.Model):
    __tablename__ = "exams"

    id = db.Column(db.Integer, primary_key=True)

    branch = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10), nullable=False)

    subject = db.Column(db.String(100), nullable=False)

    exam_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=True)

    created_by_faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=True,
        index=True,
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @staticmethod
    def today():
        return date.today()

