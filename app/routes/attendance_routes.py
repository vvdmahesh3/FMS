from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
)

from app import db
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.attendance import AttendanceRecord
from app.utils.access_control import require_role
from app.utils.role_context import get_role_context


attendance_bp = Blueprint("attendance", __name__)


@attendance_bp.route("/faculty/attendance", methods=["GET", "POST"])
@require_role("faculty", permission="attendease")
def faculty_attendance():
    """Faculty view to mark attendance for their section."""

    faculty_id = session.get("faculty_id")
    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        return redirect(url_for("faculty_auth.faculty_login"))

    # Resolve date (default: today)
    date_str = request.values.get("date")
    if date_str:
        try:
            attendance_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            attendance_date = AttendanceRecord.today()
            flash("Invalid date format. Using today instead.", "error")
    else:
        attendance_date = AttendanceRecord.today()

    # All active students for this faculty/section
    students = (
        Student.query.filter_by(
            faculty_id=faculty.faculty_id,
            is_active=True,
            is_pending=False,
        )
        .order_by(Student.full_name.asc())
        .all()
    )

    # Existing records so we can pre-fill form or update on submit
    existing_records = AttendanceRecord.query.filter_by(
        faculty_id=faculty.faculty_id,
        attendance_date=attendance_date,
    ).all()
    records_by_student = {r.student_id: r for r in existing_records}

    if request.method == "POST":
        for student in students:
            status = request.form.get(f"status_{student.id}", "absent")
            note = request.form.get(f"note_{student.id}", "").strip() or None

            record = records_by_student.get(student.id)
            if record:
                record.status = status
                record.note = note
            else:
                record = AttendanceRecord(
                    student_id=student.id,
                    faculty_id=faculty.faculty_id,
                    attendance_date=attendance_date,
                    status=status,
                    note=note,
                )
                db.session.add(record)

        db.session.commit()
        flash("Attendance saved successfully.", "success")
        return redirect(
            url_for(
                "attendance.faculty_attendance",
                date=attendance_date.strftime("%Y-%m-%d"),
            )
        )

    return render_template(
        "attendance/faculty_attendance.html",
        faculty=faculty,
        students=students,
        attendance_date=attendance_date,
        records_by_student=records_by_student,
    )


@attendance_bp.route("/student/attendance")
@require_role("student", permission="attendease")
def student_attendance():
    """Student view to see their own attendance history and summary."""

    context = get_role_context()
    if not context or context.get("role") != "student":
        return redirect(url_for("auth.role_select"))

    student = context["user"]

    records = (
        AttendanceRecord.query.filter_by(student_id=student.id)
        .order_by(AttendanceRecord.attendance_date.desc())
        .all()
    )

    total_days = len(records)
    present_days = sum(1 for r in records if r.status == "present")
    absent_days = sum(1 for r in records if r.status == "absent")
    leave_days = sum(1 for r in records if r.status == "leave")

    attendance_percent = 0.0
    if total_days:
        attendance_percent = round((present_days / total_days) * 100, 2)

    return render_template(
        "attendance/student_attendance.html",
        user=student,
        records=records,
        total_days=total_days,
        present_days=present_days,
        absent_days=absent_days,
        leave_days=leave_days,
        attendance_percent=attendance_percent,
    )

