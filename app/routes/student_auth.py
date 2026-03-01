from flask import Blueprint, render_template, request, redirect, flash, session, url_for
from werkzeug.security import check_password_hash
from app.models.student import Student
from app.models.faculty import Faculty
from app.utils.audit import log_action
from app.utils.notification_service import notify_faculty_manual_registration

student_auth_bp = Blueprint("student_auth", __name__)

# =============================
# STUDENT LOGIN
# =============================
@student_auth_bp.route("/student/login", methods=["GET", "POST"])
def student_login():

    if request.method == "POST":

        # Safe extraction
        pin = request.form.get("pin", "").strip()
        password = request.form.get("password", "").strip()

        # Basic validation
        if not pin or not password:
            flash("PIN and Password are required", "error")
            return redirect(url_for("student_auth.student_login"))

        # Verify PIN exists
        student = Student.query.filter_by(pin_number=pin).first()

        if not student:
            log_action(
                action="STUDENT_LOGIN_FAILED_NOT_FOUND",
                role="student",
                user_id=pin
            )
            flash("Your PIN number was not located in the academic server. If your faculty has not yet uploaded records, you may register manually.", "error")
            return redirect(url_for("student_auth.student_login"))

        # Check account status
        if student.is_pending:
            flash("Registration submitted. Awaiting faculty approval.", "warning")
            return redirect(url_for("student_auth.student_login"))

        if not student.is_active:
            flash("Your account is currently inactive. Please contact your faculty.", "error")
            return redirect(url_for("student_auth.student_login"))

        # Password verification
        if not student.check_password(password):
            log_action(
                action="STUDENT_LOGIN_FAILED_PASSWORD",
                role="student",
                user_id=pin
            )
            flash("Incorrect password", "error")
            return redirect(url_for("student_auth.student_login"))

        # Create session
        session.clear()
        session["role"] = "student"
        session["student_id"] = student.id

        log_action(
            action="STUDENT_LOGIN_SUCCESS",
            role="student",
            user_id=student.pin_number
        )

        if student.must_change_password:
            flash("Welcome! You must reset your password before continuing.", "warning")
            # TODO: redirect to reset_password page
            return redirect(url_for("central_dashboard.central_dashboard"))

        return redirect(url_for("central_dashboard.central_dashboard"))

    return render_template("auth/student_login.html")


# =============================
# STUDENT MANUAL REGISTRATION
# =============================
@student_auth_bp.route("/student/register", methods=["GET", "POST"])
def student_register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        pin = request.form.get("pin", "").strip()
        password = request.form.get("password", "").strip()
        branch = request.form.get("branch", "").strip()
        year = request.form.get("year", "").strip()
        section = request.form.get("section", "").strip().upper()
        teacher_name = request.form.get("teacher_name", "").strip()

        # Validate Required
        if not all([full_name, pin, password, branch, year, section, teacher_name]):
            flash("All mandatory fields must be filled.", "error")
            return redirect(url_for("student_auth.student_register"))

        # Check if already exists
        if Student.query.filter_by(pin_number=pin).first():
            flash("This PIN is already associated with an account. If this is an error, contact administration.", "error")
            return redirect(url_for("student_auth.student_register"))

        # Find faculty matching the details
        faculty = Faculty.query.filter_by(department=branch, section=section).first()

        if not faculty:
            flash("No faculty found for the specified Branch/Section combination. Please verify your details.", "error")
            return redirect(url_for("student_auth.student_register"))

        # Create Pending Student Profile
        from app import db
        student = Student(
            pin_number=pin,
            full_name=full_name,
            branch=branch,
            section=section,
            year=int(year),
            faculty_id=faculty.faculty_id,
            created_via="manual",
            is_active=False,
            is_pending=True,
            must_change_password=False
        )
        student.set_password(password)

        db.session.add(student)
        db.session.flush()  # Get student.id for notification

        # Notify the faculty about this manual registration
        notify_faculty_manual_registration(faculty, student)

        db.session.commit()

        log_action(
            action="STUDENT_MANUAL_REGISTRATION",
            role="student",
            user_id=pin
        )

        flash("Registration submitted! Awaiting faculty approval.", "success")
        return redirect(url_for("student_auth.student_login"))

    return render_template("auth/student_register.html")