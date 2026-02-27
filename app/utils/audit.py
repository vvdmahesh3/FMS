from flask import request
from app import db
from app.models.audit_log import AuditLog

def log_action(action, role, user_id=None):
    log = AuditLog(
        action=action,
        role=role,
        user_id=str(user_id) if user_id else None,
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
