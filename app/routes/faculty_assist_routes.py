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
from app.models.faculty_assist import FacultyTask
from app.utils.access_control import require_role
from app.utils.role_context import get_role_context


faculty_assist_bp = Blueprint("faculty_assist", __name__)


@faculty_assist_bp.route("/faculty/assist", methods=["GET", "POST"])
@require_role("faculty", permission="facultyassist")
def dashboard():
    """FacultyAssist dashboard: quick tasks panel for a faculty."""

    context = get_role_context()
    faculty = context["user"]

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "other").strip() or "other"
        due_date_str = request.form.get("due_date", "").strip()

        if not title:
            flash("Task title is required.", "error")
            return redirect(url_for("faculty_assist.dashboard"))

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            except ValueError:
                flash("Invalid due date.", "error")
                return redirect(url_for("faculty_assist.dashboard"))

        task = FacultyTask(
            faculty_id=faculty.faculty_id,
            title=title,
            category=category,
            due_date=due_date,
        )
        db.session.add(task)
        db.session.commit()

        flash("Task added to FacultyAssist.", "success")
        return redirect(url_for("faculty_assist.dashboard"))

    # Tasks for this faculty
    tasks = (
        FacultyTask.query.filter_by(faculty_id=faculty.faculty_id)
        .order_by(FacultyTask.is_completed.asc(), FacultyTask.due_date.asc().nulls_last())
        .all()
    )

    today = FacultyTask.today()
    due_today = [t for t in tasks if t.due_date == today and not t.is_completed]
    upcoming = [t for t in tasks if t.due_date and t.due_date > today and not t.is_completed]
    overdue = [t for t in tasks if t.due_date and t.due_date < today and not t.is_completed]

    return render_template(
        "faculty_assist/dashboard.html",
        user=faculty,
        tasks=tasks,
        due_today=len(due_today),
        upcoming=len(upcoming),
        overdue=len(overdue),
    )


@faculty_assist_bp.route("/faculty/assist/toggle/<int:task_id>", methods=["POST"])
@require_role("faculty", permission="facultyassist")
def toggle_task(task_id):
    """Mark a task as completed / not completed."""

    context = get_role_context()
    faculty = context["user"]

    task = FacultyTask.query.filter_by(
        id=task_id,
        faculty_id=faculty.faculty_id,
    ).first_or_404()

    task.is_completed = not task.is_completed
    db.session.commit()

    return redirect(url_for("faculty_assist.dashboard"))

