"""Flask application entry point for the E-Commerce Sales Analytics dashboard."""

from __future__ import annotations

import sys
from pathlib import Path

from flask import Flask, send_from_directory
from flask_cors import CORS

# Ensure project root is on sys.path when executed directly via `python backend/app.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.api import dashboard_bp  # noqa: E402
from backend.config import (  # noqa: E402
    DEBUG,
    FRONTEND_DIR,
    HOST,
    MAX_CONTENT_LENGTH,
    PORT,
    PROCESSED_CSV_PATH,
    RAW_CSV_PATH,
)


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        static_folder=str(FRONTEND_DIR),
        static_url_path="",
    )
    app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
    app.config["RAW_CSV_PATH"] = RAW_CSV_PATH
    app.config["PROCESSED_CSV_PATH"] = PROCESSED_CSV_PATH

    if test_config:
        app.config.update(test_config)

    CORS(app)
    app.register_blueprint(dashboard_bp)

    @app.get("/")
    def serve_index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=HOST, port=PORT, debug=DEBUG)
