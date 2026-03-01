# app/models/cross_section_request.py

from app import db
from datetime import datetime


class CrossSectionRequest(db.Model):
    __tablename__ = "cross_section_requests"

    id = db.Column(db.Integer, primary_key=True)

    # Requester (Faculty A who wants access)
    requester_faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=False
    )
    requester_department = db.Column(db.String(50), nullable=False)
    requester_section = db.Column(db.String(10), nullable=False)

    # Target (Faculty B whose student data is requested)
    target_faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=False
    )
    target_department = db.Column(db.String(50), nullable=False)
    target_section = db.Column(db.String(10), nullable=False)

    # Request reason (optional but good practice)
    reason = db.Column(db.Text, nullable=True)

    # Status: pending → approved/rejected
    status = db.Column(db.String(20), default="pending")  # pending, approved, rejected
    responded_at = db.Column(db.DateTime, nullable=True)

    # HOD notification tracking
    hod_notified = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint(
            'requester_faculty_id', 'target_faculty_id',
            name='unique_cross_section_pair'
        ),
    )

    def approve(self):
        self.status = "approved"
        self.responded_at = datetime.utcnow()

    def reject(self):
        self.status = "rejected"
        self.responded_at = datetime.utcnow()

    def __repr__(self):
        return f"<CrossSectionReq {self.requester_section}→{self.target_section} [{self.status}]>"
