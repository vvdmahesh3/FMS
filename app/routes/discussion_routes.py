from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)

from app import db
from app.models.discussion import DiscussionTopic, DiscussionMessage
from app.utils.access_control import require_role
from app.utils.role_context import get_role_context


discussion_bp = Blueprint("discussion", __name__)


@discussion_bp.route("/discussion", methods=["GET", "POST"])
@require_role("faculty", permission="discussionroom")
def faculty_discussion():
    """Faculty view: manage topics for their section."""

    context = get_role_context()
    faculty = context["user"]

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Topic title is required.", "error")
            return redirect(url_for("discussion.faculty_discussion"))

        topic = DiscussionTopic(
            faculty_id=faculty.faculty_id,
            section=faculty.section,
            branch=faculty.department,
            title=title,
            created_by_role="faculty",
            created_by_name=faculty.full_name,
        )
        db.session.add(topic)
        db.session.commit()
        flash("Discussion topic created.", "success")
        return redirect(url_for("discussion.faculty_discussion"))

    topics = (
        DiscussionTopic.query.filter_by(
            faculty_id=faculty.faculty_id,
            section=faculty.section,
            branch=faculty.department,
        )
        .order_by(DiscussionTopic.created_at.desc())
        .all()
    )

    return render_template(
        "discussion/faculty_topics.html",
        user=faculty,
        topics=topics,
    )


@discussion_bp.route("/discussion/topic/<int:topic_id>", methods=["GET", "POST"])
def discussion_thread(topic_id):
    """Shared thread view for both faculty and students (role-aware)."""

    context = get_role_context()
    role = context.get("role")
    user = context.get("user")

    if role not in ("faculty", "student"):
        return redirect(url_for("auth.role_select"))

    topic = DiscussionTopic.query.get_or_404(topic_id)

    # Basic guard: only same section/branch can view
    if role == "faculty":
        if user.faculty_id != topic.faculty_id:
            return redirect(url_for("central_dashboard.central_dashboard"))
        display_name = user.full_name
    else:
        # student
        if user.faculty_id != topic.faculty_id:
            return redirect(url_for("central_dashboard.central_dashboard"))
        display_name = user.full_name

    if request.method == "POST":
        content = request.form.get("content", "").strip()
        if not content:
            flash("Message cannot be empty.", "error")
            return redirect(url_for("discussion.discussion_thread", topic_id=topic.id))

        msg = DiscussionMessage(
            topic_id=topic.id,
            sender_role=role,
            sender_name=display_name,
            content=content,
        )
        db.session.add(msg)
        db.session.commit()

        return redirect(url_for("discussion.discussion_thread", topic_id=topic.id))

    messages = (
        DiscussionMessage.query.filter_by(topic_id=topic.id)
        .order_by(DiscussionMessage.created_at.asc())
        .all()
    )

    return render_template(
        "discussion/thread.html",
        user=user,
        role=role,
        topic=topic,
        messages=messages,
    )


@discussion_bp.route("/student/discussion", methods=["GET"])
@require_role("student", permission="discussionroom")
def student_discussion():
    """Student view: list topics created for their section."""

    context = get_role_context()
    student = context["user"]

    topics = (
        DiscussionTopic.query.filter_by(
            faculty_id=student.faculty_id,
            section=student.section,
            branch=student.branch,
        )
        .order_by(DiscussionTopic.created_at.desc())
        .all()
    )

    return render_template(
        "discussion/student_topics.html",
        user=student,
        topics=topics,
    )

