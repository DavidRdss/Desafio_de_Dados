from pathlib import Path

from flask import Flask, jsonify

from config import Config
from .extensions import db
from .routes import meals_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    Path(app.config["INSTANCE_DIR"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    app.register_blueprint(meals_bp)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "message": "API de refeições online."}), 200

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"message": "Recurso não encontrado."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"message": "Método HTTP não permitido para este recurso."}), 405

    with app.app_context():
        db.create_all()

    return app
