# app/routes/notification_routes.py
# API endpoints for the notification system

from flask import Blueprint, jsonify, session, request
from app import db
from app.utils.notification_service import get_notifications, get_unread_count, mark_as_read, mark_all_read

notification_bp = Blueprint("notifications", __name__)


@notification_bp.route("/api/notifications")
def get_user_notifications():
    """Get notifications for the current logged-in user."""
    role = session.get("role")
    if not role:
        return jsonify({"error": "Not authenticated"}), 401

    # Determine user identifier based on role
    if role == "hod":
        user_id = session.get("hod_id")
    elif role == "faculty":
        user_id = session.get("faculty_id")
    elif role == "student":
        user_id = session.get("student_id")
    else:
        return jsonify({"error": "Invalid role"}), 400

    unread_only = request.args.get("unread", "false").lower() == "true"
    limit = min(int(request.args.get("limit", 50)), 100)

    notifications = get_notifications(role, user_id, unread_only=unread_only, limit=limit)
    unread = get_unread_count(role, user_id)

    return jsonify({
        "notifications": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "category": n.category,
                "is_read": n.is_read,
                "action_url": n.action_url,
                "action_label": n.action_label,
                "created_at": n.created_at.isoformat() if n.created_at else None,
                "sender_role": n.sender_role,
            }
            for n in notifications
        ],
        "unread_count": unread,
    })


@notification_bp.route("/api/notifications/<int:notif_id>/read", methods=["POST"])
def mark_notification_read(notif_id):
    """Mark a single notification as read."""
    role = session.get("role")
    if not role:
        return jsonify({"error": "Not authenticated"}), 401

    notif = mark_as_read(notif_id)
    if not notif:
        return jsonify({"error": "Notification not found"}), 404

    return jsonify({"status": "ok"})


@notification_bp.route("/api/notifications/read-all", methods=["POST"])
def mark_notifications_all_read():
    """Mark all notifications as read for current user."""
    role = session.get("role")
    if not role:
        return jsonify({"error": "Not authenticated"}), 401

    if role == "hod":
        user_id = session.get("hod_id")
    elif role == "faculty":
        user_id = session.get("faculty_id")
    elif role == "student":
        user_id = session.get("student_id")
    else:
        return jsonify({"error": "Invalid role"}), 400

    mark_all_read(role, user_id)
    return jsonify({"status": "ok"})


@notification_bp.route("/api/notifications/count")
def get_notification_count():
    """Quick endpoint for notification badge count."""
    role = session.get("role")
    if not role:
        return jsonify({"count": 0})

    if role == "hod":
        user_id = session.get("hod_id")
    elif role == "faculty":
        user_id = session.get("faculty_id")
    elif role == "student":
        user_id = session.get("student_id")
    else:
        return jsonify({"count": 0})

    return jsonify({"count": get_unread_count(role, user_id)})
