from flask import Blueprint, render_template, request, redirect, flash, session, url_for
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
        faculty_id = request.form.get("faculty_id", "").strip()
        pin = request.form.get("pin", "").strip()
        password = request.form.get("password", "").strip()

        # Basic validation — faculty_id + PIN + password all required
        if not faculty_id or not pin or not password:
            flash("Faculty ID, PIN, and Password are all required.", "error")
            return redirect(url_for("student_auth.student_login"))

        # ─── Step 1: Find student by PIN + Faculty ID (scoped lookup) ───
        student = Student.query.filter_by(
            pin_number=pin,
            faculty_id=faculty_id
        ).first()

        if not student:
            log_action(
                action="STUDENT_LOGIN_FAILED_NOT_FOUND",
                role="student",
                user_id=pin
            )
            flash(
                "Your PIN was not located under this Faculty ID. "
                "If your faculty has not yet uploaded records, you may register manually.",
                "error"
            )
            return redirect(url_for("student_auth.student_login"))

        # ─── Step 2: Check if student has actually registered ───
        if not student.is_registered:
            flash(
                "Your record exists in the system but you haven't registered yet. "
                "Please complete your registration first.",
                "warning"
            )
            return redirect(url_for("student_auth.student_register"))

        # ─── Step 3: Check account status ───
        if student.is_pending:
            flash("Registration submitted. Awaiting faculty approval.", "warning")
            return redirect(url_for("student_auth.student_login"))

        if not student.is_active:
            flash("Your account is currently inactive. Please contact your faculty.", "error")
            return redirect(url_for("student_auth.student_login"))

        # ─── Step 4: Password verification ───
        if not student.check_password(password):
            log_action(
                action="STUDENT_LOGIN_FAILED_PASSWORD",
                role="student",
                user_id=pin
            )
            flash("Incorrect password.", "error")
            return redirect(url_for("student_auth.student_login"))

        # ─── Step 5: Create session ───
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
            # TODO: redirect to reset_password page when implemented
            return redirect(url_for("central_dashboard.central_dashboard"))

        return redirect(url_for("central_dashboard.central_dashboard"))

    return render_template("auth/student_login.html")


# =============================
# STUDENT REGISTRATION
# =============================
@student_auth_bp.route("/student/register", methods=["GET", "POST"])
def student_register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        pin = request.form.get("pin", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()
        branch = request.form.get("branch", "").strip()
        year = request.form.get("year", "").strip()
        section = request.form.get("section", "").strip().upper()
        faculty_id = request.form.get("faculty_id", "").strip()
        teacher_name = request.form.get("teacher_name", "").strip()
        hod_name = request.form.get("hod_name", "").strip()

        # Optional fields
        email = request.form.get("email", "").strip() or None
        dob = request.form.get("dob", "").strip() or None
        cgpa = request.form.get("cgpa", "").strip() or None

        # ─── Validation: All mandatory fields ───
        if not all([full_name, pin, password, branch, year, section, faculty_id, teacher_name]):
            flash("All mandatory fields must be filled.", "error")
            return redirect(url_for("student_auth.student_register"))

        # ─── Validation: Password match ───
        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("student_auth.student_register"))

        # ─── Validation: Password strength ───
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "error")
            return redirect(url_for("student_auth.student_register"))

        # ─── Validation: Faculty ID exists and matches branch/section ───
        faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()

        if not faculty:
            flash("Invalid Faculty ID. Please verify with your class teacher.", "error")
            return redirect(url_for("student_auth.student_register"))

        if not faculty.approved:
            flash("This faculty account is not yet approved. Please contact administration.", "error")
            return redirect(url_for("student_auth.student_register"))

        # ─── Check: Does this PIN already exist for this faculty? ───
        from app import db

        existing = Student.query.filter_by(
            pin_number=pin,
            faculty_id=faculty_id
        ).first()

        if existing:
            # ── CASE A: Faculty pre-loaded record, student hasn't registered yet ──
            if not existing.is_registered:
                # CONVERT pre-loaded → pending registered account
                existing.full_name = full_name  # Update with student's own input
                existing.branch = branch
                existing.section = section
                existing.year = int(year) if year else existing.year
                existing.email = email
                existing.hod_name = hod_name
                existing.dob = dob
                existing.cgpa = cgpa
                existing.set_password(password)  # Student's chosen password replaces temp
                existing.is_registered = True
                existing.is_active = False       # Deactivate until faculty re-approves
                existing.is_pending = True        # Needs faculty approval
                existing.must_change_password = False  # Student chose their own password

                db.session.flush()

                # Notify the faculty about this registration claim
                notify_faculty_manual_registration(faculty, existing)

                db.session.commit()

                log_action(
                    action="STUDENT_CLAIMED_PRELOADED_RECORD",
                    role="student",
                    user_id=pin
                )

                flash(
                    "Your record was found and linked! "
                    "Awaiting faculty approval before you can login.",
                    "success"
                )
                return redirect(url_for("student_auth.student_login"))

            # ── CASE B: Student has already registered with this PIN ──
            else:
                flash(
                    "This PIN is already registered under this Faculty ID. "
                    "If this is an error, contact your faculty.",
                    "error"
                )
                return redirect(url_for("student_auth.student_register"))
        else:
            # ── CASE C: PIN not in faculty's pre-loaded data (manual registration) ──
            # Verify the faculty's department/section matches the student's input
            if faculty.department.upper() != branch.upper() or faculty.section.upper() != section.upper():
                flash(
                    f"Branch/Section mismatch. Faculty {faculty_id} manages "
                    f"{faculty.department} Section {faculty.section}. "
                    f"You entered {branch} Section {section}.",
                    "error"
                )
                return redirect(url_for("student_auth.student_register"))

            # Create new pending manual registration
            student = Student(
                pin_number=pin,
                full_name=full_name,
                branch=branch,
                section=section,
                year=int(year) if year else None,
                faculty_id=faculty_id,
                email=email,
                hod_name=hod_name,
                dob=dob,
                cgpa=cgpa,
                created_via="manual",
                is_active=False,
                is_pending=True,
                is_registered=True,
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