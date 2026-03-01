from flask import Blueprint, render_template, redirect, url_for, session, request, jsonify
from app.utils.role_context import get_role_context
from app.utils.notification_service import (
    get_notifications, get_unread_count,
    notify_faculty_approved, notify_faculty_rejected,
    notify_hod_cross_section
)
from app.utils.audit import log_action
from app.models.faculty import Faculty
from app.models.student import Student
from app.models.hod import HOD
from app.models.notification import Notification
from app.models.cross_section_request import CrossSectionRequest
from app import db
from datetime import datetime

central_dashboard_bp = Blueprint("central_dashboard", __name__)


@central_dashboard_bp.route("/dashboard")
def central_dashboard():
    context = get_role_context()

    if not context or context.get("role") is None:
        return redirect(url_for("auth.role_select"))

    role = context["role"]
    user = context["user"]

    # ─── HOD Dashboard Context ───
    if role == "hod":
        pending_faculty = Faculty.query.filter_by(
            approved=False,
            department=user.department
        ).all()

        approved_faculty = Faculty.query.filter_by(
            approved=True,
            department=user.department
        ).all()

        total_students = Student.query.join(
            Faculty, Student.faculty_id == Faculty.faculty_id
        ).filter(Faculty.department == user.department).count()

        # Notification count
        notif_count = get_unread_count("hod", user.id)

        return render_template(
            "dashboard/hod_dashboard.html",
            role=role,
            user=user,
            permissions=context["permissions"],
            pending_faculty=pending_faculty,
            approved_faculty=approved_faculty,
            total_students=total_students,
            notif_count=notif_count,
        )

    # ─── Faculty Dashboard Context ───
    if role == "faculty":
        students = Student.query.filter_by(
            faculty_id=user.faculty_id,
            is_active=True,
            is_pending=False
        ).all()

        pending_students = Student.query.filter_by(
            faculty_id=user.faculty_id,
            is_pending=True
        ).all()

        # Cross-section requests received
        incoming_requests = CrossSectionRequest.query.filter_by(
            target_faculty_id=user.faculty_id,
            status="pending"
        ).all()

        # Cross-section access granted to this faculty
        granted_access = CrossSectionRequest.query.filter_by(
            requester_faculty_id=user.faculty_id,
            status="approved"
        ).all()

        notif_count = get_unread_count("faculty", user.faculty_id)

        return render_template(
            "dashboard/faculty_dashboard.html",
            role=role,
            user=user,
            permissions=context["permissions"],
            students=students,
            pending_students=pending_students,
            incoming_requests=incoming_requests,
            granted_access=granted_access,
            notif_count=notif_count,
        )

    # ─── Student Dashboard Context ───
    if role == "student":
        notif_count = get_unread_count("student", user.id)

        return render_template(
            "dashboard/student_dashboard.html",
            role=role,
            user=user,
            permissions=context["permissions"],
            notif_count=notif_count,
        )

    return redirect(url_for("auth.role_select"))


# ═══════════════════════════════════
# HOD: APPROVE FACULTY
# ═══════════════════════════════════
@central_dashboard_bp.route("/hod/approve/<int:faculty_id>", methods=["POST"])
def approve_faculty(faculty_id):
    if session.get("role") != "hod":
        return redirect("/")

    hod = HOD.query.get(session.get("hod_id"))
    if not hod:
        return redirect("/")

    faculty = Faculty.query.get_or_404(faculty_id)

    # Check faculty belongs to HOD's department
    if faculty.department != hod.department:
        return redirect("/dashboard")

    faculty.approved = True
    faculty.approved_at = datetime.utcnow()
    faculty.approved_by = f"{hod.first_name} {hod.last_name}"

    # Send notification to faculty
    notify_faculty_approved(faculty, hod)

    db.session.commit()

    log_action(
        action=f"FACULTY_APPROVED ({faculty.faculty_id}, Section {faculty.section})",
        role="hod",
        user_id=hod.id
    )

    return redirect("/dashboard")


# ═══════════════════════════════════
# HOD: REJECT FACULTY
# ═══════════════════════════════════
@central_dashboard_bp.route("/hod/reject/<int:faculty_id>", methods=["POST"])
def reject_faculty(faculty_id):
    if session.get("role") != "hod":
        return redirect("/")

    hod = HOD.query.get(session.get("hod_id"))
    if not hod:
        return redirect("/")

    faculty = Faculty.query.get_or_404(faculty_id)

    # Send notification before deletion
    notify_faculty_rejected(faculty, hod)
    db.session.commit()  # commit notification first

    log_action(
        action=f"FACULTY_REJECTED ({faculty.faculty_id})",
        role="hod",
        user_id=hod.id
    )

    db.session.delete(faculty)
    db.session.commit()

    return redirect("/dashboard")
