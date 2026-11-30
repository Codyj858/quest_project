from questing import create_app
from questing.extensions import db

app = create_app("development")

with app.app_context():
    print("ENGINE URL:", db.engine.url)