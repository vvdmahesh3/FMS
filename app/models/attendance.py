from datetime import date, datetime

from app import db


class AttendanceRecord(db.Model):
    __tablename__ = "attendance_records"

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False,
        index=True,
    )

    faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=False,
        index=True,
    )

    attendance_date = db.Column(db.Date, nullable=False, index=True)

    # present / absent / leave
    status = db.Column(db.String(10), nullable=False, default="present")

    note = db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    __table_args__ = (
        # One record per student per day
        db.UniqueConstraint(
            "student_id",
            "attendance_date",
            name="uq_attendance_student_day",
        ),
    )

    @staticmethod
    def today():
        return date.today()

