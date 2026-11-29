from flask import Blueprint, jsonify, request, g, current_app
from functools import wraps
import jwt
from questing.models import db, User, Quest

quests_bp = Blueprint("quests", __name__)


@quests_bp.get("/health")
def health():
    return jsonify({"status": "users ok"})

def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.lower().startswith("bearer "):
            return jsonify({
                 "error": {
                      "code": "AUTHENTICATION_REQUIRED",
                      "message": "missing or invalid token"
                 }
            }), 401

        token = auth_header.split(" ", 1)[1]

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
                options={"require": ["exp"], "verify_exp": True},
            )
            print("AUTH DECODED PAYLOAD:", payload)
        
        except jwt.ExpiredSignatureError as e:
            print("JWT EXPIRED:", repr(e))
            return jsonify({
                 "error": {
                      "code": "AUTHENTICATION_REQUIRED",
                      "message": "token has expired. Please log in again"
                 }
            }), 401
        except jwt.InvalidTokenError as e:
            print("JWT ERROR:", repr(e))
            return jsonify({
                 "error": {
                      "code": "AUTHENTICATION_REQUIRED",
                      "message": "invalid token"
                 }
            }), 401
        g.user_id = int(payload.get("sub"))
        g.role = payload.get("role")

        return f(*args, **kwargs)
    return wrapper


@quests_bp.route("/quests", methods=["POST"])
@require_auth
def create_quest():
    data = request.get_json() or {}
    if not data.get("objective") or not data.get("description") or not data.get("status"):
            return jsonify({
                 "error": {
                      "code": "INVALID_BODY",
                      "message": "a JSON body is required"
                 }
            }), 400
    quest = Quest(
        user_id=g.user_id,
        objective=data["objective"],
        description=data["description"],
        status=data["status"]
    )

    db.session.add(quest)
    db.session.commit()

    return jsonify({
        "id": quest.id,
        "user_id": quest.user_id,
        "objective": quest.objective,
        "description": quest.description,
        "status": quest.status,
        "created_at": quest.created_at.isoformat()
    }), 201

@quests_bp.route("/quests", methods=["GET"])
@require_auth
def list_quests():
    user_id = g.user_id
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    if page <= 0 or per_page <= 0 or per_page > 50:
         return jsonify({
              "error": {
                   "code": "INVALID_PAGINATION",
                   "message": "page and per_page must be postive integers, per_page at most 50"
              }
         }), 400
         
    base_query = Quest.query.filter_by(user_id=g.user_id).order_by(Quest.id)

    total = base_query.count()
    if total == 0:
         pages = 0
    else:
         pages = (total + per_page - 1) // per_page

    quests = (
         base_query
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
    )

    quest_list = []
    for quest in quests:
            quest_list.append({
                "id": quest.id,
                "user_id": quest.user_id,
                "objective": quest.objective,
                "description": quest.description,
                "status": quest.status,
            })
    return jsonify({
         "page": page,
         "per_page": per_page,
         "total": total,
         "pages": pages,
         "items": quest_list
    }), 200

@quests_bp.route("/quests/<int:quest_id>", methods=["GET"])
@require_auth
def get_quest(quest_id):
    quest = Quest.query.get(quest_id)
    if quest is None:
        return jsonify({
             "error": {
                  "code": "QUEST_NOT_FOUND",
                  "message": "missing or invalid quest"
             }
        }), 404
    elif g.role != "admin" and quest.user_id != g.user_id:
         return jsonify({
              "error": {
                   "code": "FORBIDDEN_QUEST_ACCESS",
                   "message": "missing or invalid quest"
              }
         }), 403
    return jsonify({
            "id": quest.id,
            "user_id": quest.user_id,
            "objective": quest.objective,
            "description": quest.description,
            "status": quest.status,
            "created_at": quest.created_at.isoformat()
        }), 200

@quests_bp.route("/quests/<int:quest_id>", methods=["PATCH"])
@require_auth
def update_quest(quest_id):
    quest = Quest.query.get(quest_id)
    if quest is None:
          return jsonify({
               "error": {
                    "code": "QUEST_NOT_FOUND",
                    "message": "missing or invalid quest"
               }
          }), 404
    elif g.role != "admin" and quest.user_id != g.user_id:
         return jsonify({
                "error": {
                        "code": "FORBIDDEN_QUEST_ACCESS",
                        "message": "missing or invalid quest"
                }
            }), 403
    data = request.get_json()
    if not data:
        return jsonify({
             "error": {
                  "code": "INVALID_BODY",
                  "message": "a JSON body is required"
             }
        }), 400
     
    updated = False
    if "description" in data:
        quest.description = data["description"]
        updated = True
    if "objective" in data:
         quest.objective = data["objective"]
         updated = True
    if "status" in data:
         quest.status = data["status"]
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
                "id": quest.id,
                "user_id": quest.user_id,
                "objective": quest.objective,
                "description": quest.description,
                "status": quest.status,
                "created_at": quest.created_at.isoformat()
            }), 200


@quests_bp.route("/quests/<int:quest_id>", methods=["DELETE"])
@require_auth
def delete_quest(quest_id):
    quest = Quest.query.get(quest_id)
    if quest is None:
        return jsonify({
                "error": {
                    "code": "QUEST_NOT_FOUND",
                    "message": "missing or invalid quest"
                }
            }), 404
    elif g.role != "admin" and quest.user_id != g.user_id:
            return jsonify({
                "error": {
                        "code": "FORBIDDEN_QUEST_ACCESS",
                        "message": "missing or invalid quest"
                }
            }), 403
    
    db.session.delete(quest)
    db.session.commit()

    return "", 204



@quests_bp.route("/admin/test", methods=["GET"])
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