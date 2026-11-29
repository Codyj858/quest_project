from flask import Blueprint, jsonify, request, g, current_app
import jwt
from questing.models import db, User
from questing.routes import require_auth

users_bp = Blueprint("users", __name__)

@users_bp.route("/me", methods=["GET"])
@require_auth
def get_my_profile():
    user_id = g.user_id

    user = User.query.get(user_id)
    if user is None:
        return jsonify({
            "error": {
                "code": "USER_NOT_FOUND",
                "message": "user not found"
            }
        }), 404

    return jsonify({
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat()
    }), 200

@users_bp.route("/me", methods=["PATCH"])
@require_auth
def update_my_profile():
    user_id = g.user_id

    user = User.query.get(user_id)
    if user is None:
        return jsonify({
            "error": {
                "code": "USER_NOT_FOUND",
                "message": "user not found"
            }
        }), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({
            "error": {
                "code": "INVALID_BODY",
                "message": "a JSON body is required"
            }
        }), 400

    updated = False
    if "username" in data:
        user.username = data["username"]
        updated = True

    if not updated:
        return jsonify({
            "error": {
                "code": "INVALID_BODY",
                "message": "no valid fields to update"
            }
        }), 400

    db.session.commit()

    return jsonify({
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat()
    }), 200

    