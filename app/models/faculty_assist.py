from datetime import datetime, date

from app import db


class FacultyTask(db.Model):
    __tablename__ = "faculty_tasks"

    id = db.Column(db.Integer, primary_key=True)

    faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=False,
        index=True,
    )

    title = db.Column(db.String(200), nullable=False)

    # "assignment", "exam", "meeting", "lecture", "other"
    category = db.Column(db.String(30), nullable=False, default="other")

    due_date = db.Column(db.Date, nullable=True)

    is_completed = db.Column(db.Boolean, default=False, index=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    @staticmethod
    def today():
        return date.today()

