from flask import Blueprint, render_template, redirect, url_for, session
from app.utils.role_context import get_role_context
from app.models.faculty import Faculty
from app import db
from datetime import datetime

central_dashboard_bp = Blueprint("central_dashboard", __name__)

@central_dashboard_bp.route("/dashboard")
def central_dashboard():
    context = get_role_context()

    if not context or context.get("role") is None:
        return redirect(url_for("auth.role_select"))

    pending_faculty = []
    if context["role"] == "hod":
        pending_faculty = Faculty.query.filter_by(approved=False).all()

    return render_template(
        "auth/central_dashboard.html",
        role=context["role"],
        user=context["user"],
        permissions=context["permissions"],
        pending_faculty=pending_faculty
    )

# ✅ APPROVE FACULTY (HOD ONLY)
@central_dashboard_bp.route("/hod/approve/<int:faculty_id>", methods=["POST"])
def approve_faculty(faculty_id):
    if session.get("role") != "hod":
        return redirect("/")

    faculty = Faculty.query.get_or_404(faculty_id)
    faculty.approved = True
    faculty.approved_at = datetime.utcnow()
    faculty.approved_by = session.get("hod_id")

    db.session.commit()
    return redirect("/dashboard")

# ❌ REJECT FACULTY (OPTIONAL BUT CLEAN)
@central_dashboard_bp.route("/hod/reject/<int:faculty_id>", methods=["POST"])
def reject_faculty(faculty_id):
    if session.get("role") != "hod":
        return redirect("/")

    faculty = Faculty.query.get_or_404(faculty_id)
    db.session.delete(faculty)
    db.session.commit()

    return redirect("/dashboard")
