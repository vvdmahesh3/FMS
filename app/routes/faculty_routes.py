from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session, flash
from app import db
import secrets
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.hod import HOD
from app.models.cross_section_request import CrossSectionRequest
from app.utils.student_parser import parse_student_file
from app.utils.access_control import require_role
from app.utils.audit import log_action
from app.utils.notification_service import (
    notify_student_profile_created,
    notify_student_approved,
    notify_student_rejected,
    notify_cross_section_request,
    notify_cross_section_response,
    notify_hod_cross_section,
)
from datetime import datetime

faculty_bp = Blueprint("faculty", __name__)

# =============================
# UPLOAD PAGE
# =============================
@faculty_bp.route("/faculty/upload")
@require_role("faculty", permission="upload_students")
def upload_page():

    faculty_id = session.get("faculty_id")
    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()

    if not faculty:
        return redirect(url_for("faculty_auth.faculty_login"))

    if not faculty.approved:
        flash("Your account is pending HOD approval.", "warning")
        return redirect(url_for("faculty_auth.faculty_login"))

    # Fetch pending manual registrations
    pending_students = Student.query.filter_by(
        faculty_id=faculty_id,
        is_pending=True
    ).all()

    return render_template(
        "auth/faculty_student_upload.html",
        faculty=faculty,
        pending_students=pending_students
    )

# =============================
# UPLOAD STUDENTS (with notifications)
# =============================
@faculty_bp.route("/faculty/upload-students", methods=["POST"])
@require_role("faculty", permission="upload_students")
def upload_students():

    faculty_id = session.get("faculty_id")
    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()

    if not faculty or not faculty.approved:
        return jsonify({
            "status": "error",
            "message": "Account pending HOD approval"
        })

    file = request.files.get("file")
    if not file:
        return jsonify({
            "status": "error",
            "message": "No file uploaded"
        })

    try:
        parsed = parse_student_file(file)

        students = parsed.get("students", [])
        missing_fields = parsed.get("missing_fields", [])
        row_errors = parsed.get("errors", [])

        inserted = 0
        skipped_existing = 0

        for s in students:
            exists = Student.query.filter_by(
                pin_number=s["pin_number"],
                faculty_id=faculty.faculty_id
            ).first()

            if exists:
                skipped_existing += 1
                continue

            student = Student(
                pin_number=s["pin_number"],
                full_name=s["full_name"],
                branch=s.get("branch") or faculty.department,
                section=s.get("section") or faculty.section,
                year=s.get("year"),
                faculty_id=faculty.faculty_id,
                created_via="faculty",
                is_active=False,          # NOT active until student registers + faculty approves
                is_pending=False,
                is_registered=False,      # Pre-loaded placeholder — student must register to claim
                must_change_password=False,
                password_hash=None,       # No password — student sets their own during registration
            )

            db.session.add(student)
            db.session.flush()  # Get the student.id

            inserted += 1

        # Mark faculty as having uploaded
        faculty.has_uploaded_students = True
        faculty.last_upload_at = datetime.utcnow()

        db.session.commit()

        log_action(
            action=f"STUDENT_UPLOAD ({inserted} inserted, {skipped_existing} skipped)",
            role="faculty",
            user_id=faculty.faculty_id
        )

        return jsonify({
            "status": "success",
            "inserted": inserted,
            "skipped_existing": skipped_existing,
            "warnings": {
                "missing_optional_columns": missing_fields,
                "row_errors": row_errors[:10]
            }
        })

    except Exception as e:
        db.session.rollback()

        try:
            log_action(
                action="STUDENT_UPLOAD_FAILED",
                role="faculty",
                user_id=faculty.faculty_id
            )
        except Exception:
            pass  # Don't let audit logging failure mask the original error

        return jsonify({
            "status": "error",
            "message": str(e)
        })


# =============================
# APPROVE STUDENT (with notification)
# =============================
@faculty_bp.route("/faculty/approve-student/<int:student_id>", methods=["POST"])
@require_role("faculty")
def approve_student(student_id):
    faculty_id = session.get("faculty_id")
    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    student = Student.query.filter_by(id=student_id, faculty_id=faculty_id, is_pending=True).first()

    if student and faculty:
        student.is_pending = False
        student.is_active = True
        student.is_registered = True  # Confirm registration on approval

        notify_student_approved(student, faculty)
        db.session.commit()

        flash(f"Student {student.full_name} ({student.pin_number}) approved.", "success")
        log_action("STUDENT_APPROVED", "faculty", student.pin_number)

    return redirect(url_for("faculty.upload_page"))


# =============================
# REJECT STUDENT (with notification)
# =============================
@faculty_bp.route("/faculty/reject-student/<int:student_id>", methods=["POST"])
@require_role("faculty")
def reject_student(student_id):
    faculty_id = session.get("faculty_id")
    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    student = Student.query.filter_by(id=student_id, faculty_id=faculty_id, is_pending=True).first()

    if student and faculty:
        student_name = student.full_name
        student_pin = student.pin_number

        notify_student_rejected(student, faculty)

        if student.created_via == "faculty":
            # Revert to pre-loaded placeholder — don't destroy faculty-uploaded data
            student.is_registered = False
            student.is_pending = False
            student.is_active = False
            student.password_hash = None
            student.must_change_password = False
        else:
            # Manual registration — no pre-loaded data to preserve → delete
            db.session.delete(student)

        db.session.commit()

        flash(f"Registration for {student_name} rejected.", "error")
        log_action("STUDENT_REJECTED", "faculty", student_pin)

    return redirect(url_for("faculty.upload_page"))


# =============================
# CROSS-SECTION: SEND REQUEST
# =============================
@faculty_bp.route("/faculty/request-access", methods=["POST"])
@require_role("faculty")
def request_cross_section():
    faculty_id = session.get("faculty_id")
    requester = Faculty.query.filter_by(faculty_id=faculty_id).first()

    if not requester:
        return jsonify({"status": "error", "message": "Faculty not found"}), 404

    target_fid = request.form.get("target_faculty_id", "").strip()
    reason = request.form.get("reason", "").strip()

    target = Faculty.query.filter_by(faculty_id=target_fid).first()
    if not target:
        return jsonify({"status": "error", "message": "Target faculty not found"}), 404

    if target.faculty_id == requester.faculty_id:
        return jsonify({"status": "error", "message": "Cannot request your own section"}), 400

    # Check if request already exists
    existing = CrossSectionRequest.query.filter_by(
        requester_faculty_id=requester.faculty_id,
        target_faculty_id=target.faculty_id
    ).first()

    if existing:
        return jsonify({"status": "error", "message": f"Request already {existing.status}"}), 400

    req = CrossSectionRequest(
        requester_faculty_id=requester.faculty_id,
        requester_department=requester.department,
        requester_section=requester.section,
        target_faculty_id=target.faculty_id,
        target_department=target.department,
        target_section=target.section,
        reason=reason,
        status="pending"
    )
    db.session.add(req)

    # Notify target faculty
    notify_cross_section_request(target, requester)

    db.session.commit()

    log_action(
        action=f"CROSS_SECTION_REQUEST ({requester.section}→{target.section})",
        role="faculty",
        user_id=requester.faculty_id
    )

    return jsonify({"status": "success", "message": "Request sent"})


# =============================
# CROSS-SECTION: RESPOND
# =============================
@faculty_bp.route("/faculty/respond-access/<int:req_id>", methods=["POST"])
@require_role("faculty")
def respond_cross_section(req_id):
    faculty_id = session.get("faculty_id")
    action = request.form.get("action", "").strip().lower()  # "approve" or "reject"

    # Validate action input
    if action not in ("approve", "reject"):
        flash("Invalid action. Must be approve or reject.", "error")
        return redirect(url_for("central_dashboard.central_dashboard"))

    cross_req = CrossSectionRequest.query.filter_by(
        id=req_id,
        target_faculty_id=faculty_id,
        status="pending"
    ).first()

    if not cross_req:
        flash("Request not found or already processed.", "error")
        return redirect(url_for("central_dashboard.central_dashboard"))

    requester = Faculty.query.filter_by(faculty_id=cross_req.requester_faculty_id).first()
    target = Faculty.query.filter_by(faculty_id=faculty_id).first()

    if not requester or not target:
        flash("Faculty record not found. Cannot process request.", "error")
        return redirect(url_for("central_dashboard.central_dashboard"))

    if action == "approve":
        cross_req.approve()
        accepted = True
    else:
        cross_req.reject()
        accepted = False

    # Notify requester of response
    notify_cross_section_response(requester, target, accepted)

    # Notify HOD about this cross-section event
    hods = HOD.query.filter_by(department=target.department).all()
    for hod in hods:
        notify_hod_cross_section(hod, requester, target, action)

    cross_req.hod_notified = True
    db.session.commit()

    log_action(
        action=f"CROSS_SECTION_{action.upper()} ({cross_req.requester_section}→{cross_req.target_section})",
        role="faculty",
        user_id=faculty_id
    )

    flash(f"Cross-section request {action}d.", "success" if accepted else "info")
    return redirect(url_for("central_dashboard.central_dashboard"))


# =============================
# CROSS-SECTION: VIEW STUDENTS (read-only)
# =============================
@faculty_bp.route("/faculty/view-section/<string:target_faculty_id>")
@require_role("faculty")
def view_cross_section_students(target_faculty_id):
    faculty_id = session.get("faculty_id")

    # Check if access was granted
    access = CrossSectionRequest.query.filter_by(
        requester_faculty_id=faculty_id,
        target_faculty_id=target_faculty_id,
        status="approved"
    ).first()

    if not access:
        flash("Access denied. You don't have permission to view this section.", "error")
        return redirect(url_for("central_dashboard.central_dashboard"))

    target = Faculty.query.filter_by(faculty_id=target_faculty_id).first()
    students = Student.query.filter_by(
        faculty_id=target_faculty_id,
        is_active=True
    ).all()

    return render_template(
        "dashboard/cross_section_view.html",
        target_faculty=target,
        students=students,
        read_only=True
    )
