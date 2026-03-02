from datetime import datetime

from app import db


class DiscussionTopic(db.Model):
    __tablename__ = "discussion_topics"

    id = db.Column(db.Integer, primary_key=True)

    # Class / section context
    faculty_id = db.Column(
        db.String(50),
        db.ForeignKey("faculties.faculty_id"),
        nullable=False,
        index=True,
    )
    section = db.Column(db.String(10), nullable=False)
    branch = db.Column(db.String(50), nullable=False)

    title = db.Column(db.String(200), nullable=False)
    created_by_role = db.Column(db.String(20), nullable=False)  # "faculty" / "student"
    created_by_name = db.Column(db.String(100), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    messages = db.relationship(
        "DiscussionMessage",
        backref="topic",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )


class DiscussionMessage(db.Model):
    __tablename__ = "discussion_messages"

    id = db.Column(db.Integer, primary_key=True)

    topic_id = db.Column(
        db.Integer,
        db.ForeignKey("discussion_topics.id"),
        nullable=False,
        index=True,
    )

    sender_role = db.Column(db.String(20), nullable=False)  # "faculty" / "student"
    sender_name = db.Column(db.String(100), nullable=False)

    content = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

