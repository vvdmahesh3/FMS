# app/utils/notification_service.py
# Central service for creating notifications across the system

from app import db
from app.models.notification import Notification


def notify(recipient_role, recipient_id, title, message,
           category="info", action_url=None, action_label=None,
           sender_role=None, sender_id=None,
           related_entity=None, related_entity_id=None):
    """
    Create a notification for any user in the system.

    Usage:
        notify("hod", hod.id, "New Faculty", "John registered...", category="approval")
        notify("faculty", faculty.faculty_id, "Approved!", "HOD approved...", category="assignment")
        notify("student", student.id, "Profile Created", "Complete your...", category="profile")
    """
    notif = Notification(
        recipient_role=recipient_role,
        recipient_id=str(recipient_id),
        title=title,
        message=message,
        category=category,
        action_url=action_url,
        action_label=action_label,
        sender_role=sender_role,
        sender_id=str(sender_id) if sender_id else None,
        related_entity=related_entity,
        related_entity_id=str(related_entity_id) if related_entity_id else None,
    )
    db.session.add(notif)
    # Note: caller is responsible for db.session.commit()
    # This allows batching multiple notifications in one transaction
    return notif


def get_notifications(role, user_id, unread_only=False, limit=50):
    """Get notifications for a user, newest first."""
    query = Notification.query.filter_by(
        recipient_role=role,
        recipient_id=str(user_id)
    )
    if unread_only:
        query = query.filter_by(is_read=False)

    return query.order_by(Notification.created_at.desc()).limit(limit).all()


def get_unread_count(role, user_id):
    """Get count of unread notifications."""
    return Notification.query.filter_by(
        recipient_role=role,
        recipient_id=str(user_id),
        is_read=False
    ).count()


def mark_as_read(notification_id):
    """Mark a single notification as read."""
    notif = Notification.query.get(notification_id)
    if notif:
        notif.mark_read()
        db.session.commit()
    return notif


def mark_all_read(role, user_id):
    """Mark all notifications as read for a user."""
    from datetime import datetime
    Notification.query.filter_by(
        recipient_role=role,
        recipient_id=str(user_id),
        is_read=False
    ).update({
        "is_read": True,
        "read_at": datetime.utcnow()
    })
    db.session.commit()


# ─── Pre-built notification templates ───

def notify_hod_new_faculty(hod, faculty):
    """HOD gets notified when a faculty registers."""
    return notify(
        recipient_role="hod",
        recipient_id=hod.id,
        title="New Faculty Registration",
        message=f"{faculty.full_name} has registered as class teacher for Section {faculty.section}. Awaiting your approval.",
        category="approval",
        action_url="/dashboard",
        action_label="Review Now",
        sender_role="faculty",
        sender_id=faculty.faculty_id,
        related_entity="faculty",
        related_entity_id=faculty.id,
    )


def notify_faculty_approved(faculty, hod):
    """Faculty gets notified when HOD approves them."""
    return notify(
        recipient_role="faculty",
        recipient_id=faculty.faculty_id,
        title="Account Approved!",
        message=f"Your account has been approved by HOD. You are assigned to Section {faculty.section}. Your Faculty ID: {faculty.faculty_id}. Please login and upload your student data.",
        category="assignment",
        action_url="/faculty/login",
        action_label="Login Now",
        sender_role="hod",
        sender_id=hod.id,
        related_entity="faculty",
        related_entity_id=faculty.id,
    )


def notify_faculty_rejected(faculty, hod):
    """Faculty gets notified when HOD rejects them."""
    return notify(
        recipient_role="faculty",
        recipient_id=faculty.faculty_id,
        title="Registration Rejected",
        message=f"Your registration for Section {faculty.section} has been rejected by the HOD. Please contact administration for details.",
        category="system",
        sender_role="hod",
        sender_id=hod.id,
        related_entity="faculty",
        related_entity_id=faculty.id,
    )


def notify_faculty_upload_reminder(faculty):
    """Remind faculty to upload student data."""
    return notify(
        recipient_role="faculty",
        recipient_id=faculty.faculty_id,
        title="Upload Student Data",
        message=f"You haven't uploaded student data for Section {faculty.section} yet. Please upload your student master file to enable student access.",
        category="upload",
        action_url="/faculty/upload",
        action_label="Upload Now",
        related_entity="faculty",
        related_entity_id=faculty.id,
    )


def notify_faculty_manual_registration(faculty, student):
    """Faculty gets notified when a student manually registers under their section."""
    return notify(
        recipient_role="faculty",
        recipient_id=faculty.faculty_id,
        title="New Student Registration",
        message=f"{student.full_name} (PIN: {student.pin_number}) has manually registered for your section ({faculty.section}). Please review and approve.",
        category="approval",
        action_url="/faculty/upload",
        action_label="Review",
        sender_role="student",
        sender_id=student.id,
        related_entity="student",
        related_entity_id=student.id,
    )


def notify_student_profile_created(student, faculty):
    """Student gets notified when their profile is created by faculty upload."""
    return notify(
        recipient_role="student",
        recipient_id=student.id,
        title="Profile Created",
        message=f"Your academic profile has been created by {faculty.full_name}. Login with your PIN and temporary password, then complete your profile.",
        category="profile",
        action_url="/student/login",
        action_label="Login",
        sender_role="faculty",
        sender_id=faculty.faculty_id,
        related_entity="student",
        related_entity_id=student.id,
    )


def notify_student_approved(student, faculty):
    """Student gets notified when faculty approves their manual registration."""
    return notify(
        recipient_role="student",
        recipient_id=student.id,
        title="Registration Approved",
        message=f"Your registration has been approved by {faculty.full_name}. You can now login with your PIN and password.",
        category="approval",
        action_url="/student/login",
        action_label="Login Now",
        sender_role="faculty",
        sender_id=faculty.faculty_id,
        related_entity="student",
        related_entity_id=student.id,
    )


def notify_student_rejected(student, faculty):
    """Student gets notified when faculty rejects their manual registration."""
    return notify(
        recipient_role="student",
        recipient_id=student.id,
        title="Registration Rejected",
        message=f"Your manual registration was rejected by {faculty.full_name}. Please verify your details and try again, or contact your class teacher.",
        category="system",
        sender_role="faculty",
        sender_id=faculty.faculty_id,
        related_entity="student",
        related_entity_id=student.id,
    )


def notify_cross_section_request(target_faculty, requester_faculty):
    """Target faculty is notified of cross-section data request."""
    return notify(
        recipient_role="faculty",
        recipient_id=target_faculty.faculty_id,
        title="Cross-Section Access Request",
        message=f"{requester_faculty.full_name} (Section {requester_faculty.section}) is requesting access to your student data.",
        category="cross_section",
        action_url="/faculty/dashboard",
        action_label="Review Request",
        sender_role="faculty",
        sender_id=requester_faculty.faculty_id,
        related_entity="cross_section",
    )


def notify_hod_cross_section(hod, requester_faculty, target_faculty, action):
    """HOD gets notified about cross-section actions."""
    return notify(
        recipient_role="hod",
        recipient_id=hod.id,
        title=f"Cross-Section {action.title()}",
        message=f"Section {requester_faculty.section} ({requester_faculty.full_name}) requested access to Section {target_faculty.section} ({target_faculty.full_name}). Status: {action.upper()}",
        category="cross_section",
        sender_role="faculty",
        sender_id=target_faculty.faculty_id,
        related_entity="cross_section",
    )


def notify_cross_section_response(requester_faculty, target_faculty, accepted):
    """Requester faculty is notified of cross-section response."""
    status = "approved" if accepted else "rejected"
    return notify(
        recipient_role="faculty",
        recipient_id=requester_faculty.faculty_id,
        title=f"Access {status.title()}",
        message=f"{target_faculty.full_name} (Section {target_faculty.section}) has {status} your request to access their student data.",
        category="cross_section",
        sender_role="faculty",
        sender_id=target_faculty.faculty_id,
    )
