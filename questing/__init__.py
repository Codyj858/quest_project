from .extensions import db, migrate
from flask import Flask, jsonify
from config import DevelopmentConfig, TestingConfig, ProductionConfig

def create_app_with_config(config_name):
    app = Flask(__name__)
    if config_name == "development":
        app.config.from_object(DevelopmentConfig) 
    elif config_name == "testing":
        app.config.from_object(TestingConfig)
    elif config_name == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)

    print("DB URL:", app.config["SQLALCHEMY_DATABASE_URI"])

    db.init_app(app)
    migrate.init_app(app, db)

    from .routes import quests_bp
    from .admin_routes import admin_bp
    from .auth_routes import auth_bp
    from .user_routes import users_bp
    app.register_blueprint(quests_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp, url_prefix="/users")

    from . import models

    @app.errorhandler(404)
    def handle_404(error):
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "resource not found"
            }
        }), 404
    @app.errorhandler(400)
    def handle_400(error):
        return jsonify({
            "error": {
                "code": "BAD_REQUEST",
                "message": "malformed request"
            }
        }), 400
    @app.errorhandler(401)
    def handle_401(error):
        return jsonify({
            "error": {
                "code": "AUTHENTICATION_REQUIRED",
                "message": "valid authentication credentials are required"
            }
        }), 401
    
    @app.errorhandler(403)
    def handle_403(error):
        return jsonify({
            "error": {
                "code": "FORBIDDEN",
                "message": "you are not allowed to access this resource"
            }
        }), 403
    @app.errorhandler(405)
    def handle_405(error):
        return jsonify({
            "error": {
                "code": "METHOD_NOT_ALLOWED",
                "message": "this method is not allowed on this endpoint"
            }
        }), 405
    @app.errorhandler(500)
    def handle_500(error):
        return jsonify({
            "error": {
                "code": "SERVER_ERROR",
                "message": "an unexpected error has occured"
            }
        }), 500
    
    return app

def create_app():
    config_name = "development"
    return create_app_with_config(config_name)
def create_production_app():
    return create_app_with_config("production")
app = create_production_app()