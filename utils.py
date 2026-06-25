"""Shared helpers for routes."""
from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request


def success(data=None, status=200, **kwargs):
    payload = {"success": True, **(data or {}), **kwargs}
    return jsonify(payload), status


def error(message, status=400):
    return jsonify({"success": False, "message": message}), status


def jwt_required_custom(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception as e:
            return error(str(e), 401)
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception as e:
            return error(str(e), 401)
        identity = get_jwt_identity()
        if identity.get("role") != "admin":
            return error("Admin access required", 403)
        return fn(*args, **kwargs)
    return wrapper


def faculty_or_admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception as e:
            return error(str(e), 401)
        identity = get_jwt_identity()
        if identity.get("role") not in ("admin", "faculty"):
            return error("Faculty or Admin access required", 403)
        return fn(*args, **kwargs)
    return wrapper
