from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)

from app import db
from app.models.event import Event
from app.utils.access_control import require_role
from app.utils.role_context import get_role_context


event_bp = Blueprint("event", __name__)


@event_bp.route("/faculty/events", methods=["GET", "POST"])
@require_role("faculty", permission="eventplanner")
def faculty_events():
    """EventPlanner – faculty side to publish section events."""

    context = get_role_context()
    faculty = context["user"]

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip() or None
        date_str = request.form.get("event_date", "").strip()
        time_str = request.form.get("start_time", "").strip()

        if not all([title, date_str]):
            flash("Title and date are required.", "error")
            return redirect(url_for("event.faculty_events"))

        try:
            event_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            start_time = (
                datetime.strptime(time_str, "%H:%M").time() if time_str else None
            )
        except ValueError:
            flash("Invalid date or time.", "error")
            return redirect(url_for("event.faculty_events"))

        ev = Event(
            branch=faculty.department,
            section=faculty.section,
            title=title,
            description=description,
            event_date=event_date,
            start_time=start_time,
            created_by_faculty_id=faculty.faculty_id,
        )
        db.session.add(ev)
        db.session.commit()

        flash("Event added.", "success")
        return redirect(url_for("event.faculty_events"))

    events = (
        Event.query.filter_by(
            branch=faculty.department,
            section=faculty.section,
        )
        .order_by(Event.event_date.asc())
        .all()
    )

    return render_template(
        "event/faculty_events.html",
        user=faculty,
        events=events,
    )


@event_bp.route("/student/events", methods=["GET"])
@require_role("student", permission="eventplanner")
def student_events():
    """EventPlanner – student side view of upcoming events."""

    context = get_role_context()
    student = context["user"]

    events = (
        Event.query.filter_by(
            branch=student.branch,
            section=student.section,
        )
        .order_by(Event.event_date.asc())
        .all()
    )

    return render_template(
        "event/student_events.html",
        user=student,
        events=events,
    )

