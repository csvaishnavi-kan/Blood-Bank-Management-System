from functools import wraps
from flask import session, jsonify


def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return jsonify({
                "message": "Login required"
            }), 401

        if session.get("role") != "admin":
            return jsonify({
                "message": "Admin access required"
            }), 403

        return function(*args, **kwargs)

    return wrapper