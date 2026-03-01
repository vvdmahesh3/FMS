from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from app import db
from app.models.faculty import Faculty
from app.models.hod import HOD
from app.utils.audit import log_action
from app.utils.notification_service import notify_hod_new_faculty

faculty_auth_bp = Blueprint("faculty_auth", __name__)

# =============================
# FACULTY ID GENERATOR
# =============================
def generate_faculty_id(name, dept, year):
    base = f"{name[:3].upper()}-{dept.upper()}-{year}"
    count = Faculty.query.filter(Faculty.faculty_id.like(f"{base}-%")).count()
    return f"{base}-{count + 1:02d}"

# =============================
# FACULTY GATEWAY
# =============================
@faculty_auth_bp.route("/faculty/gateway")
def faculty_gateway():
    return render_template("auth/faculty_gateway.html")

# =============================
# FACULTY REGISTER
# =============================
@faculty_auth_bp.route("/faculty/register", methods=["GET", "POST"])
def faculty_register():
    if request.method == "POST":

        # 1. Safely extract all fields
        full_name = request.form.get("full_name", "").strip()
        department = request.form.get("department", "").strip()
        section = request.form.get("section", "").strip()
        hod_name = request.form.get("hod_name", "").strip()
        total_students = request.form.get("total_students", "").strip()
        year = request.form.get("year", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # 2. Validation: No empty fields
        if not all([full_name, department, section, hod_name, total_students, year, password]):
            return jsonify({"status": "error", "message": "All fields are required to initialize profile."})

        # 3. Validation: Password Match & Length
        if password != confirm_password:
            return jsonify({"status": "error", "message": "Passwords mismatch. Please re-enter."})

        if len(password) < 6:
            return jsonify({"status": "error", "message": "Security Policy: Password must be at least 6 characters."})

        # 4. Check for existing Department/Section constraints
        existing_faculty = Faculty.query.filter_by(department=department, section=section).first()
        if existing_faculty:
            return jsonify({"status": "error", "message": f"Conflict: A class teacher is already registered for {department} - {section}."})

        # 5. Generate System ID
        faculty_id = generate_faculty_id(full_name, department, year)

        # 6. Database Record Creation (approved = False)
        faculty = Faculty(
            faculty_id=faculty_id,
            full_name=full_name,
            department=department,
            section=section.upper(),
            year=int(year) if year else None,
            hod_name=hod_name,
            total_students=int(total_students),
            approved=False
        )
        faculty.set_password(password)

        db.session.add(faculty)
        db.session.flush()  # Get the faculty.id before commit

        # 7. Notify HOD(s) of this department
        hods = HOD.query.filter_by(department=department).all()
        for hod in hods:
            notify_hod_new_faculty(hod, faculty)

        db.session.commit()

        log_action(
            action="FACULTY_REGISTERED_AWAITING_HOD",
            role="faculty",
            user_id=faculty_id
        )

        return jsonify({
            "status": "success",
            "faculty_id": faculty_id,
            "note": "Pending HOD approval"
        })

    return render_template("auth/faculty_register.html")

# =============================
# FACULTY LOGIN
# =============================
@faculty_auth_bp.route("/faculty/login", methods=["GET", "POST"])
def faculty_login():
    if request.method == "POST":

        faculty_id = request.form.get("faculty_id", "").strip()
        password = request.form.get("password", "")

        if not faculty_id or not password:
            flash("Faculty ID and Password are required", "error")
            return redirect(url_for("faculty_auth.faculty_login"))

        faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()

        if not faculty:
            log_action(action="FACULTY_LOGIN_FAILED_NOT_FOUND", role="faculty", user_id=faculty_id)
            flash("Invalid Faculty ID or Password", "error")
            return redirect(url_for("faculty_auth.faculty_login"))

        if not faculty.check_password(password):
            log_action(action="FACULTY_LOGIN_FAILED_PASSWORD", role="faculty", user_id=faculty_id)
            flash("Incorrect password", "error")
            return redirect(url_for("faculty_auth.faculty_login"))

        if not faculty.approved:
            log_action(action="FACULTY_LOGIN_BLOCKED_PENDING", role="faculty", user_id=faculty_id)
            flash("Your account is pending HOD approval.", "warning")
            return redirect(url_for("faculty_auth.faculty_login"))

        session.clear()
        session["role"] = "faculty"
        session["faculty_id"] = faculty.faculty_id

        log_action(
            action="FACULTY_LOGIN_SUCCESS",
            role="faculty",
            user_id=faculty.faculty_id
        )

        # Redirect to faculty dashboard instead of upload page
        return redirect(url_for("central_dashboard.central_dashboard"))

    return render_template("auth/faculty_login.html")
