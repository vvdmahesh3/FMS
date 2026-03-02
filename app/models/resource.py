from datetime import datetime

from app import db


class Resource(db.Model):
    __tablename__ = "resources"

    id = db.Column(db.Integer, primary_key=True)

    branch = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10), nullable=False)

    title = db.Column(db.String(200), nullable=False)

    # "book", "notes", "assignment", "other"
    category = db.Column(db.String(30), nullable=False, default="other")

    # For now just store a URL or short path/identifier
    url = db.Column(db.String(300), nullable=True)

    description = db.Column(db.Text, nullable=True)

    created_by_faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=True,
        index=True,
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

