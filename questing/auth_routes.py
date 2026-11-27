from flask import Blueprint, jsonify, request, current_app
from questing.models import db, User
from datetime import datetime, timedelta
import jwt

MIN_USERNAME = 3
MAX_USERNAME = 80
MIN_PASSWORD = 8
MAX_PASSWORD = 128

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify(
            {
            "error": {
                "code": "INVALID_INPUT",
                "message": "username and password required"
            }
        }), 400
    if len(username) < MIN_USERNAME or len(username) > MAX_USERNAME:
        return jsonify({
            "error": {
                "code": "INVALID_INPUT",
                "message": f"username must be between {MIN_USERNAME} and {MAX_USERNAME} characters"
            }
        }), 400
    if len(password) < MIN_PASSWORD or len(password) > MAX_PASSWORD:
        return jsonify({
            "error": {
                "code": "INVALID_INPUT",
                "message": f"password must be between {MIN_PASSWORD} and {MAX_PASSWORD} characters"
            }
        }), 400
    if User.query.filter_by(username=username).first():
            return jsonify({
                "error": {
                    "code": "USERNAME_TAKEN",
                    "message": "username already in use"
                }
            }), 409
    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat()
        }), 201

@auth_bp.post("/login")
def login():
     data = request.get_json(silent=True) or {}
     username = data.get("username")
     password = data.get("password")
     if not username or not password:
          return jsonify({
               "error": {
                    "code": "INVALID_INPUT",
                    "message": "username and password required"
               }
            }), 400
     user = User.query.filter_by(username=username).first()
     if user is None or not user.check_password(password):
          return jsonify({
                "error": {
                    "code":"INVALID_INPUT",
                    "message": "invalid username or password"
                }  
            }), 401
     lifetime_seconds = current_app.config["JWT_LIFETIME_SECONDS"]
     exp = datetime.utcnow() + timedelta(seconds=lifetime_seconds)
     payload = {
          "sub": str(user.id),
          "role": user.role,
          "exp": int(exp.timestamp()),
     }

     secret = current_app.config["JWT_SECRET_KEY"]
     print("DEBUG payload:", payload)
     print("DEBUG secret:", bool(secret))
     print("DEBUG config keys:",
           current_app.config.get("JWT_SECRET_KEY"),
           current_app.config.get("JWT_LIFETIME_SECONDS"))
     token = jwt.encode(payload, secret, algorithm="HS256")

     return jsonify({"access_token": token}), 200