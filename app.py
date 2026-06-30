import os
import sys
import logging
from logging.handlers import RotatingFileHandler

from flask import Flask

from config import Config
from routes.main_routes import main_bp
from routes.api_routes import api_bp
from routes.dataset_routes import dataset_bp
from routes.ml_routes import ml_bp
from services.dataset_service import DatasetService


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config["DATA_DIR"], exist_ok=True)
    os.makedirs(app.config["UPLOAD_DIR"], exist_ok=True)
    os.makedirs(app.config["LOG_DIR"], exist_ok=True)

    configure_logging(app)

    dataset_service = DatasetService(app.config["UPLOAD_DIR"])
    app.config["DATASET_SERVICE"] = dataset_service

    register_blueprints(app)
    inject_config(app)

    app.logger.info("Health Informatics Research Companion started")
    return app


def configure_logging(app):
    log_file = app.config.get("LOG_FILE", "logs/app.log")
    log_format = app.config.get("LOG_FORMAT", "%(asctime)s [%(levelname)s] %(name)s - %(message)s")
    max_bytes = app.config.get("LOG_MAX_BYTES", 5 * 1024 * 1024)
    backup_count = app.config.get("LOG_BACKUP_COUNT", 3)

    formatter = logging.Formatter(log_format)

    file_handler = RotatingFileHandler(
        log_file, maxBytes=max_bytes, backupCount=backup_count
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    app.logger.setLevel(logging.DEBUG)
    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)

    for logger_name in ("utils", "services", "routes"):
        lg = logging.getLogger(logger_name)
        lg.setLevel(logging.DEBUG)
        lg.addHandler(file_handler)
        if not lg.handlers:
            lg.addHandler(console_handler)

    logging.getLogger("werkzeug").setLevel(logging.WARNING)


def register_blueprints(app):
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(dataset_bp)
    app.register_blueprint(ml_bp)


def inject_config(app):
    @app.context_processor
    def inject_globals():
        return {
            "app_name": "Health Informatics Research Companion",
            "current_year": 2024,
        }


if __name__ == "__main__":
    app = create_app()
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", 5000)),
        debug=app.config.get("DEBUG", True),
    )
