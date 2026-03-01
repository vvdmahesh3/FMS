# app/models/notification.py

from app import db
from datetime import datetime


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)

    # Who receives this notification
    recipient_role = db.Column(db.String(20), nullable=False)  # "hod", "faculty", "student"
    recipient_id = db.Column(db.String(100), nullable=False)   # hod.id, faculty.faculty_id, student.id

    # Notification content
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, default="info")
    # Categories: "approval", "assignment", "upload", "cross_section", "profile", "system", "info"

    # Optional action link
    action_url = db.Column(db.String(300), nullable=True)
    action_label = db.Column(db.String(100), nullable=True)

    # Metadata
    sender_role = db.Column(db.String(20), nullable=True)
    sender_id = db.Column(db.String(100), nullable=True)
    related_entity = db.Column(db.String(50), nullable=True)   # "faculty", "student", "cross_section"
    related_entity_id = db.Column(db.String(100), nullable=True)

    # Status
    is_read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Indexes for fast lookup
    __table_args__ = (
        db.Index("idx_notif_recipient", "recipient_role", "recipient_id"),
        db.Index("idx_notif_unread", "recipient_role", "recipient_id", "is_read"),
    )

    def mark_read(self):
        self.is_read = True
        self.read_at = datetime.utcnow()

    def __repr__(self):
        return f"<Notification [{self.category}] to {self.recipient_role}:{self.recipient_id}>"
