from .extensions import db, migrate
from flask import Flask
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
    from .auth_routes import auth_bp
    from .user_routes import users_bp
    app.register_blueprint(quests_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp, url_prefix="/users")

    from . import models

    return app

def create_app():
    config_name = "development"
    return create_app_with_config(config_name)