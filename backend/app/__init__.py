import logging
import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from .config import Config
from .extensions import db
from .routes import register_routes


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    db.init_app(app)
    jwt = JWTManager(app)

    @jwt.unauthorized_loader
    def missing_token(_reason):
        return jsonify(message="Authentication is required."), 401

    @jwt.invalid_token_loader
    def invalid_token(_reason):
        return jsonify(message="Your sign-in token is invalid. Please sign in again."), 401

    @jwt.expired_token_loader
    def expired_token(_header, _payload):
        return jsonify(message="Your session has expired. Please sign in again."), 401

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(message="Resource not found."), 404

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify(message="Resume exceeds the 5 MB upload limit."), 413

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        app.logger.exception("Unhandled server error")
        return jsonify(message="An unexpected server error occurred."), 500

    register_routes(app)
    with app.app_context():
        db.create_all()

    secret_values = (app.config["SECRET_KEY"], app.config["JWT_SECRET_KEY"])
    insecure_secret_markers = ("development-only", "replace_with", "change_me", "changeme")
    if not app.config.get("TESTING") and any(
        not value or any(marker in str(value).lower() for marker in insecure_secret_markers)
        for value in secret_values
    ):
        logging.warning(
            "Placeholder/development secrets are in use. Generate separate random "
            "SECRET_KEY and JWT_SECRET_KEY values in backend/.env."
        )

    return app
