from flask import session
from app.models.faculty import Faculty
from app.models.student import Student
from app.models.hod import HOD

def get_role_context():
    role = session.get("role")

    # ---------------- HOD ----------------
    if role == "hod":
        hod = HOD.query.get(session.get("hod_id"))
        if not hod:
            return {"role": None}

        return {
            "role": "hod",
            "user": hod,
            "permissions": {
                "ALL": True
            }
        }

    # ---------------- FACULTY ----------------
    if role == "faculty":
        faculty = Faculty.query.filter_by(
            faculty_id=session.get("faculty_id")
        ).first()

        if not faculty:
            return {"role": None}

        return {
            "role": "faculty",
            "user": faculty,
            "permissions": {
                "upload_students": True,
                "attendance": False,     # Phase-4
                "assignments": False,    # Phase-4
                "reports": False         # Phase-4
            }
        }

    # ---------------- STUDENT ----------------
    if role == "student":
        student = Student.query.get(session.get("student_id"))
        if not student:
            return {"role": None}

        return {
            "role": "student",
            "user": student,
            "permissions": {
                "view_profile": True,
                "view_assignments": False,
                "view_attendance": False
            }
        }

    return {"role": None}
