from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from app import db
import secrets
from app.models.student import Student
from app.models.faculty import Faculty
from app.utils.student_parser import parse_student_file
from app.utils.access_control import require_role
from app.utils.audit import log_action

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
        return render_template(
            "auth/pending_approval.html",
            message="Your account is pending HOD approval."
        )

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
# UPLOAD STUDENTS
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
                is_active=True,
                is_pending=False,
                must_change_password=True
            )
            
            # Generate random secure temporary password
            temp_password = secrets.token_hex(4)  # 8 characters long
            student.set_password(temp_password)

            db.session.add(student)
            inserted += 1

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

        log_action(
            action="STUDENT_UPLOAD_FAILED",
            role="faculty",
            user_id=faculty.faculty_id
        )

        return jsonify({
            "status": "error",
            "message": str(e)
        })


# =============================
# APPROVE / REJECT STUDENTS
# =============================
@faculty_bp.route("/faculty/approve-student/<int:student_id>", methods=["POST"])
@require_role("faculty")
def approve_student(student_id):
    faculty_id = session.get("faculty_id")
    student = Student.query.filter_by(id=student_id, faculty_id=faculty_id, is_pending=True).first()
    
    if student:
        student.is_pending = False
        student.is_active = True
        db.session.commit()
        from flask import flash
        flash(f"Student {student.full_name} ({student.pin_number}) approved.", "success")
        log_action("STUDENT_APPROVED", "faculty", student.pin_number)
        
    return redirect(url_for("faculty.upload_page"))

@faculty_bp.route("/faculty/reject-student/<int:student_id>", methods=["POST"])
@require_role("faculty")
def reject_student(student_id):
    faculty_id = session.get("faculty_id")
    student = Student.query.filter_by(id=student_id, faculty_id=faculty_id, is_pending=True).first()
    
    if student:
        db.session.delete(student)
        db.session.commit()
        from flask import flash
        flash(f"Registration for {student.full_name} rejected.", "error")
        log_action("STUDENT_REJECTED", "faculty", student.pin_number)
        
    return redirect(url_for("faculty.upload_page"))
