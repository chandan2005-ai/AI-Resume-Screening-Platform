from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from .extensions import db
from .models import User


def current_user():
    identity = get_jwt_identity()
    try:
        user_id = int(identity)
    except (TypeError, ValueError):
        return None
    return db.session.get(User, user_id)


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user = current_user()
        if not user or user.status != "active":
            return jsonify(message="Your account is inactive or unavailable."), 403
        return fn(*args, **kwargs)
    return wrapper


def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = current_user()
            if not user or user.status != "active":
                return jsonify(message="Your account is inactive or unavailable."), 403
            if user.role not in roles:
                return jsonify(message="You do not have permission to perform this action."), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
