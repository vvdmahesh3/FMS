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
from app.models.exam import Exam
from app.utils.access_control import require_role
from app.utils.role_context import get_role_context


exam_bp = Blueprint("exam", __name__)


@exam_bp.route("/faculty/exams", methods=["GET", "POST"])
@require_role("faculty", permission="examscheduler")
def faculty_exams():
    """Faculty view: create/view exams for their section."""

    context = get_role_context()
    faculty = context["user"]

    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        date_str = request.form.get("exam_date", "").strip()
        start_str = request.form.get("start_time", "").strip()
        end_str = request.form.get("end_time", "").strip()

        if not all([subject, date_str, start_str]):
            flash("Subject, date and start time are required.", "error")
            return redirect(url_for("exam.faculty_exams"))

        try:
            exam_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            start_time = datetime.strptime(start_str, "%H:%M").time()
            end_time = datetime.strptime(end_str, "%H:%M").time() if end_str else None
        except ValueError:
            flash("Invalid date or time format.", "error")
            return redirect(url_for("exam.faculty_exams"))

        exam = Exam(
            branch=faculty.department,
            section=faculty.section,
            subject=subject,
            exam_date=exam_date,
            start_time=start_time,
            end_time=end_time,
            created_by_faculty_id=faculty.faculty_id,
        )
        db.session.add(exam)
        db.session.commit()

        flash("Exam slot added.", "success")
        return redirect(url_for("exam.faculty_exams"))

    exams = (
        Exam.query.filter_by(
            branch=faculty.department,
            section=faculty.section,
        )
        .order_by(Exam.exam_date.asc(), Exam.start_time.asc())
        .all()
    )

    return render_template(
        "exam/faculty_exams.html",
        user=faculty,
        exams=exams,
    )


@exam_bp.route("/student/exams", methods=["GET"])
@require_role("student", permission="examscheduler")
def student_exams():
    """Student view: view-only schedule for their class."""

    context = get_role_context()
    student = context["user"]

    exams = (
        Exam.query.filter_by(
            branch=student.branch,
            section=student.section,
        )
        .order_by(Exam.exam_date.asc(), Exam.start_time.asc())
        .all()
    )

    return render_template(
        "exam/student_exams.html",
        user=student,
        exams=exams,
    )

