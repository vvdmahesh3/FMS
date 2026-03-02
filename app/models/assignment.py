from datetime import datetime, date

from app import db


class Assignment(db.Model):
    __tablename__ = "assignments"

    id = db.Column(db.Integer, primary_key=True)

    # Owner
    faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=False,
        index=True,
    )

    # Basic details
    subject = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)

    due_date = db.Column(db.Date, nullable=False)

    # "open" / "closed"
    status = db.Column(db.String(20), nullable=False, default="open")

    # Optional attached resource path / URL
    resource_url = db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    submissions = db.relationship(
        "AssignmentSubmission",
        backref="assignment",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    @staticmethod
    def today():
        return date.today()


class AssignmentSubmission(db.Model):
    __tablename__ = "assignment_submissions"

    id = db.Column(db.Integer, primary_key=True)

    assignment_id = db.Column(
        db.Integer,
        db.ForeignKey("assignments.id"),
        nullable=False,
        index=True,
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False,
        index=True,
    )

    # "pending" / "in_progress" / "submitted" / "not_submitted"
    status = db.Column(db.String(20), nullable=False, default="pending")

    remark = db.Column(db.String(255), nullable=True)

    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint(
            "assignment_id",
            "student_id",
            name="uq_assignment_student",
        ),
    )

