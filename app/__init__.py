from flask import Flask
from .models import db
from .seed import register_commands
from .routes import bp


def create_app(config=None):
    app = Flask(__name__)

    app.json.sort_keys = False

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///happytails.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if config:
        app.config.update(config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    register_commands(app)

    app.register_blueprint(bp)

    @app.get("/") # Головна сторінка
    def index():
        return {"message": "Welcome to HappyTails API"}

    @app.get("/health") # Перевірка працездатності сервера
    def health():
        return {"status": "ok"}

    return app