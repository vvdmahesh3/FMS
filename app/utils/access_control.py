from flask import session, redirect, url_for, abort
from functools import wraps
from app.utils.role_context import get_role_context

def require_role(role, permission=None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            context = get_role_context()

            if not context or context.get("role") != role:
                return redirect(url_for("auth.role_select"))

            if permission:
                perms = context.get("permissions", {})
                if not perms.get(permission):
                    abort(403)

            return func(*args, **kwargs)
        return wrapper
    return decorator
