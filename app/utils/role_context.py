# app/utils/role_context.py
# Central permission matrix for the three-level hierarchy

from flask import session
from app.models.faculty import Faculty
from app.models.student import Student
from app.models.hod import HOD


# ═══════════════════════════════════════════════════
# PERMISSION MATRIX
# ═══════════════════════════════════════════════════
PERMISSIONS = {
    "hod": {
        # Department Management
        "approve_faculty": True,
        "reject_faculty": True,
        "assign_section": True,
        "view_all_faculty": True,
        "view_all_students": True,
        "manage_department": True,

        # Cross-section oversight
        "view_cross_section_reqs": True,

        # System
        "view_audit_logs": True,
        "send_notifications": True,
        "view_notifications": True,

        # 11 Features (future — currently all True for HOD)
        "autoform": True,          # 1. AutoForm
        "attendease": True,        # 2. AttendEase
        "assigncheck": True,       # 3. AssignCheck
        "profilehub": True,        # 4. ProfileHub
        "facultyassist": True,     # 5. FacultyAssist
        "notifyboard": True,       # 6. NotifyBoard
        "docuvault": True,         # 7. DocuVault
        "examscheduler": True,     # 8. ExamScheduler
        "discussionroom": True,    # 9. DiscussionRoom
        "eventplanner": True,      # 10. EventPlanner
        "processreport": True,     # 11. ProcessReport

        "ALL": True,
    },

    "faculty": {
        # Student Management
        "upload_students": True,
        "view_own_students": True,
        "edit_own_students": True,
        "approve_manual_students": True,

        # Cross-section
        "request_cross_section": True,
        "respond_cross_section": True,

        # Profile
        "manage_profile": True,
        "view_notifications": True,

        # 11 Features (phased rollout)
        "autoform": True,          # 1. AutoForm — upload student data
        "attendease": True,        # 2. AttendEase — manage attendance
        "assigncheck": True,       # 3. AssignCheck — assignments & exams
        "profilehub": True,        # 4. ProfileHub — student profiles
        "facultyassist": True,     # 5. FacultyAssist — task management
        "notifyboard": True,       # 6. NotifyBoard — notifications
        "docuvault": True,         # 7. DocuVault — document management
        "examscheduler": True,     # 8. ExamScheduler — exam timetable
        "discussionroom": True,    # 9. DiscussionRoom — student interaction
        "eventplanner": True,      # 10. EventPlanner — events
        "processreport": True,     # 11. ProcessReport — performance tracking
    },

    "student": {
        # Read-only access
        "view_profile": True,
        "complete_profile": True,
        "view_notifications": True,

        # Students CANNOT do these
        "edit_data": False,
        "view_others": False,
        "upload_students": False,

        # 11 Features (limited student view)
        "autoform": False,         # Student can't use AutoForm
        "attendease": True,        # Can view own attendance
        "assigncheck": True,       # Can view assignments
        "profilehub": True,        # Can view/complete own profile
        "facultyassist": False,    # Faculty-only
        "notifyboard": True,       # Can view notifications
        "docuvault": True,         # Can view shared documents
        "examscheduler": True,     # Can view exam schedule
        "discussionroom": True,    # Can participate in discussions
        "eventplanner": True,      # Can view events
        "processreport": True,     # Can view own performance
    },
}


def get_role_context():
    """Build role context with user object and permissions."""
    role = session.get("role")

    # ─── HOD ───
    if role == "hod":
        hod = HOD.query.get(session.get("hod_id"))
        if not hod:
            return {"role": None}

        return {
            "role": "hod",
            "user": hod,
            "permissions": PERMISSIONS["hod"],
        }

    # ─── FACULTY ───
    if role == "faculty":
        faculty = Faculty.query.filter_by(
            faculty_id=session.get("faculty_id")
        ).first()

        if not faculty:
            return {"role": None}

        return {
            "role": "faculty",
            "user": faculty,
            "permissions": PERMISSIONS["faculty"],
        }

    # ─── STUDENT ───
    if role == "student":
        student = Student.query.get(session.get("student_id"))
        if not student:
            return {"role": None}

        return {
            "role": "student",
            "user": student,
            "permissions": PERMISSIONS["student"],
        }

    return {"role": None}
