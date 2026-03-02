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
from app.models.faculty import Faculty
from app.models.student import Student
from app.models.assignment import Assignment, AssignmentSubmission
from app.utils.access_control import require_role
from app.utils.role_context import get_role_context


assign_bp = Blueprint("assign", __name__)


@assign_bp.route("/faculty/assignments", methods=["GET", "POST"])
@require_role("faculty", permission="assigncheck")
def faculty_assignments():
    """Faculty AssignCheck dashboard: create assignments and see list."""

    context = get_role_context()
    faculty = context["user"]

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        subject = request.form.get("subject", "").strip()
        description = request.form.get("description", "").strip()
        due_date_str = request.form.get("due_date", "").strip()

        if not all([title, subject, due_date_str]):
            flash("Title, subject and due date are required.", "error")
            return redirect(url_for("assign.faculty_assignments"))

        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid due date.", "error")
            return redirect(url_for("assign.faculty_assignments"))

        assignment = Assignment(
            faculty_id=faculty.faculty_id,
            subject=subject,
            title=title,
            description=description or None,
            due_date=due_date,
        )
        db.session.add(assignment)
        db.session.commit()

        flash("Assignment created.", "success")
        return redirect(url_for("assign.faculty_assignments"))

    # List all assignments created by this faculty
    assignments = (
        Assignment.query.filter_by(faculty_id=faculty.faculty_id)
        .order_by(Assignment.due_date.desc())
        .all()
    )

    # Simple computed stats: open vs closed
    open_count = sum(1 for a in assignments if a.status == "open")
    closed_count = sum(1 for a in assignments if a.status == "closed")

    return render_template(
        "assign/faculty_assignments.html",
        user=faculty,
        assignments=assignments,
        open_count=open_count,
        closed_count=closed_count,
    )


@assign_bp.route("/faculty/assignments/<int:assignment_id>/submissions", methods=["GET", "POST"])
@require_role("faculty", permission="assigncheck")
def faculty_assignment_submissions(assignment_id):
    """View or update submission status per student for a given assignment."""

    context = get_role_context()
    faculty = context["user"]

    assignment = Assignment.query.filter_by(
        id=assignment_id, faculty_id=faculty.faculty_id
    ).first_or_404()

    # All active students in this faculty's section
    students = (
        Student.query.filter_by(
            faculty_id=faculty.faculty_id,
            is_active=True,
            is_pending=False,
        )
        .order_by(Student.full_name.asc())
        .all()
    )

    existing = AssignmentSubmission.query.filter(
        AssignmentSubmission.assignment_id == assignment.id,
        AssignmentSubmission.student_id.in_([s.id for s in students]),
    ).all()
    subs_by_student = {s.student_id: s for s in existing}

    if request.method == "POST":
        for student in students:
            status = request.form.get(f"status_{student.id}", "pending")
            remark = request.form.get(f"remark_{student.id}", "").strip() or None

            sub = subs_by_student.get(student.id)
            if sub:
                sub.status = status
                sub.remark = remark
            else:
                sub = AssignmentSubmission(
                    assignment_id=assignment.id,
                    student_id=student.id,
                    status=status,
                    remark=remark,
                )
                db.session.add(sub)

        db.session.commit()
        flash("Submission statuses updated.", "success")
        return redirect(
            url_for("assign.faculty_assignment_submissions", assignment_id=assignment.id)
        )

    return render_template(
        "assign/faculty_assignment_submissions.html",
        user=faculty,
        assignment=assignment,
        students=students,
        subs_by_student=subs_by_student,
    )


@assign_bp.route("/student/assignments", methods=["GET", "POST"])
@require_role("student", permission="assigncheck")
def student_assignments():
    """Student AssignCheck view: see assignments and update own status (hybrid)."""

    context = get_role_context()
    student = context["user"]

    # All assignments created by this student's faculty
    assignments = (
        Assignment.query.filter_by(faculty_id=student.faculty_id)
        .order_by(Assignment.due_date.asc())
        .all()
    )

    existing = AssignmentSubmission.query.filter(
        AssignmentSubmission.student_id == student.id,
        AssignmentSubmission.assignment_id.in_([a.id for a in assignments]),
    ).all()
    subs_by_assignment = {s.assignment_id: s for s in existing}

    if request.method == "POST":
        for assignment in assignments:
            status = request.form.get(f"status_{assignment.id}")
            remark = request.form.get(f"remark_{assignment.id}", "").strip() or None

            if not status:
                continue

            sub = subs_by_assignment.get(assignment.id)
            if sub:
                sub.status = status
                sub.remark = remark
            else:
                sub = AssignmentSubmission(
                    assignment_id=assignment.id,
                    student_id=student.id,
                    status=status,
                    remark=remark,
                )
                db.session.add(sub)

        db.session.commit()
        flash("Assignment status updated.", "success")
        return redirect(url_for("assign.student_assignments"))

    return render_template(
        "assign/student_assignments.html",
        user=student,
        assignments=assignments,
        subs_by_assignment=subs_by_assignment,
    )

