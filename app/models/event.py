from datetime import datetime, date, time

from app import db


class Event(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)

    branch = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10), nullable=True)  # optional if department-wide

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)

    event_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.Time, nullable=True)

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

