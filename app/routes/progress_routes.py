from flask import Blueprint, render_template, redirect, url_for

from app.models.attendance import AttendanceRecord
from app.models.assignment import Assignment, AssignmentSubmission
from app.models.student import Student
from app.utils.access_control import require_role
from app.utils.role_context import get_role_context


progress_bp = Blueprint("progress", __name__)


@progress_bp.route("/student/progress")
@require_role("student", permission="processreport")
def student_progress():
    """Student Progress Report: combines attendance + assignment status."""

    context = get_role_context()
    student = context["user"]

    # Attendance
    att_records = AttendanceRecord.query.filter_by(student_id=student.id).all()
    total_days = len(att_records)
    present_days = sum(1 for r in att_records if r.status == "present")
    absent_days = sum(1 for r in att_records if r.status == "absent")
    leave_days = sum(1 for r in att_records if r.status == "leave")
    attendance_percent = 0.0
    if total_days:
        attendance_percent = round((present_days / total_days) * 100, 2)

    # Assignments
    assignments = Assignment.query.filter_by(faculty_id=student.faculty_id).all()
    subs = AssignmentSubmission.query.filter_by(student_id=student.id).all()
    subs_by_assignment = {s.assignment_id: s for s in subs}

    total_assignments = len(assignments)
    submitted = 0
    pending = 0
    not_submitted = 0

    latest_assignment = None

    for a in assignments:
        s = subs_by_assignment.get(a.id)
        if not latest_assignment or a.due_date > latest_assignment.due_date:
            latest_assignment = a
        if not s or s.status in ("pending", "in_progress"):
            pending += 1
        elif s.status == "submitted":
            submitted += 1
        elif s.status == "not_submitted":
            not_submitted += 1

    # Simple performance score (0-100) combining attendance + assignment completion
    score = 0.0
    if total_assignments:
        assign_score = (submitted / total_assignments) * 100
    else:
        assign_score = 100.0
    score = round((attendance_percent * 0.6) + (assign_score * 0.4), 2)

    return render_template(
        "progress/student_progress.html",
        user=student,
        attendance_percent=attendance_percent,
        total_days=total_days,
        present_days=present_days,
        absent_days=absent_days,
        leave_days=leave_days,
        total_assignments=total_assignments,
        submitted=submitted,
        pending=pending,
        not_submitted=not_submitted,
        latest_assignment=latest_assignment,
        score=score,
        assignments=assignments,
        subs_by_assignment=subs_by_assignment,
    )


@progress_bp.route("/student/processreport")
@require_role("student", permission="processreport")
def student_progress_alias():
    """Alias URL so 'ProcessReport' naming also works."""
    return redirect(url_for("progress.student_progress"))


@progress_bp.route("/faculty/progress")
@require_role("faculty", permission="processreport")
def faculty_progress_overview():
    """Faculty ProgressReport view: per-student overview for their section."""

    context = get_role_context()
    faculty = context["user"]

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

    # Assignments created by this faculty
    assignments = Assignment.query.filter_by(faculty_id=faculty.faculty_id).all()
    assignment_ids = [a.id for a in assignments]

    # Preload all submissions for these students/assignments
    submissions = (
        AssignmentSubmission.query.filter(
            AssignmentSubmission.assignment_id.in_(assignment_ids)
        ).all()
        if assignment_ids
        else []
    )

    subs_by_student = {}
    for sub in submissions:
        subs_by_student.setdefault(sub.student_id, []).append(sub)

    overview = []

    for s in students:
        # Attendance per student
        att_records = AttendanceRecord.query.filter_by(student_id=s.id).all()
        total_days = len(att_records)
        present_days = sum(1 for r in att_records if r.status == "present")
        attendance_percent = 0.0
        if total_days:
            attendance_percent = round((present_days / total_days) * 100, 2)

        # Assignment completion per student
        student_subs = subs_by_student.get(s.id, [])
        total_assignments = len(assignments)
        submitted = sum(1 for sub in student_subs if sub.status == "submitted")

        if total_assignments:
            assign_score = (submitted / total_assignments) * 100
        else:
            assign_score = 100.0

        score = round((attendance_percent * 0.6) + (assign_score * 0.4), 2)

        overview.append(
            {
                "student": s,
                "attendance_percent": attendance_percent,
                "total_days": total_days,
                "present_days": present_days,
                "total_assignments": total_assignments,
                "submitted": submitted,
                "score": score,
            }
        )

    return render_template(
        "progress/faculty_progress_overview.html",
        user=faculty,
        overview=overview,
        total_assignments=len(assignments),
    )

