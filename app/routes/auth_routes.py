from flask import Blueprint, redirect, render_template, url_for, request, jsonify, session, flash
from app import db
from app.models.hod import HOD
from app.utils.audit import log_action
import random, string

auth_bp = Blueprint("auth", __name__)

# ================= ENTRY =================
@auth_bp.route("/")
def role_select():
    return render_template("auth/role_select.html")

@auth_bp.route("/student")
def student_entry():
    return redirect(url_for("student_auth.student_login"))

@auth_bp.route("/faculty")
def faculty_entry():
    return redirect(url_for("faculty_auth.faculty_gateway"))

@auth_bp.route("/hod")
def hod_gateway():
    return render_template("auth/hod_gateway.html")

# ================= LOGOUT =================
@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully", "info")
    return redirect(url_for("auth.role_select"))

# ================= HOD LOGIN =================
@auth_bp.route("/login/hod", methods=["GET", "POST"])
def hod_login():
    if request.method == "POST":
        access_code = request.form.get("access_code", "").strip()

        hod = HOD.query.filter_by(access_code=access_code).first()
        if not hod:
            log_action(
                action="HOD_LOGIN_FAILED",
                role="hod",
                user_id="UNKNOWN"
            )
            flash("Invalid access code", "error")
            return redirect(url_for("auth.hod_login"))

        session.clear()
        session["role"] = "hod"
        session["hod_id"] = hod.id

        log_action(
            action="HOD_LOGIN_SUCCESS",
            role="hod",
            user_id=hod.id
        )

        return redirect(url_for("central_dashboard.central_dashboard"))

    return render_template("auth/hod_login.html")

# ================= ACCESS CODE =================
def generate_hod_access_code(first_name, last_name, department, sections):
    base = f"{first_name[:2]}{last_name[:1]}".upper()
    dept = "".join(word[0] for word in department.split()).upper()
    rand = "".join(random.choices(string.ascii_uppercase + string.digits, k=3))
    return f"{base}-{dept}-{sections}-{rand}"

# ================= HOD ONBOARDING =================
@auth_bp.route("/hod/onboarding", methods=["GET", "POST"])
def hod_onboarding():
    if request.method == "POST":

        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        department = request.form.get("department", "").strip()
        batch_range = request.form.get("batch_range", "").strip()
        sections_count = request.form.get("sections_count", "").strip()
        
        email = request.form.get("email", "").strip()
        total_students = request.form.get("total_students", "").strip()
        total_faculties = request.form.get("total_faculties", "").strip()

        if not all([first_name, last_name, department, batch_range, sections_count]):
            return jsonify({
                "status": "error",
                "message": "All mandatory administrative fields must be filled to initialize department."
            })

        if HOD.query.filter_by(department=department).first():
            return jsonify({
                "status": "error",
                "message": f"Initialization Failed: An HOD is already registered for {department}!"
            })

        access_code = generate_hod_access_code(
            first_name,
            last_name,
            department,
            sections_count
        )

        hod = HOD(
            first_name=first_name,
            last_name=last_name,
            department=department,
            batch_range=batch_range,
            sections_count=int(sections_count),
            email=email if email else None,
            total_students=int(total_students) if total_students else None,
            total_faculties=int(total_faculties) if total_faculties else None,
            access_code=access_code
        )

        db.session.add(hod)
        db.session.commit()

        log_action(
            action="HOD_ONBOARDED",
            role="hod",
            user_id=hod.id
        )

        return jsonify({
            "status": "success",
            "access_code": access_code
        })

    return render_template("auth/hod_onboarding.html")
