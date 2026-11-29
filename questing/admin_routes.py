from flask import Blueprint, jsonify, request, g, current_app
import jwt
from questing.models import db, User
from questing.routes import require_auth

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/test", methods=["GET"])
@require_auth
def ping_admin():
    if g.role != "admin":
        return jsonify({
             "error": {
                  "code": "FORBIDDEN",
                  "message": "admin access required"
             }
        }), 403
    return jsonify({"status": "admin ok"}), 200