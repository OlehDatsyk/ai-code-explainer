"""
app.py

Flask application entry point for AI Code Explainer.

Routes:
    GET  /                     -> Renders the single-page UI.
    POST /api/explain          -> Full structured analysis (function calling
                                   + structured output). Returns JSON matching
                                   the CodeAnalysis schema.
    POST /api/explain/stream   -> Server-Sent Events stream of a narrative,
                                   markdown-formatted explanation.
    GET  /healthz               -> Liveness check.
"""

from __future__ import annotations

import json
import logging
from typing import Optional

from flask import Flask, Response, jsonify, render_template, request, stream_with_context

from config import Config, ConfigurationError, configure_logging
from explainer import CodeExplainerService

logger = logging.getLogger(__name__)


def create_app() -> Flask:
    """Application factory. Builds and wires up the Flask app."""
    app = Flask(__name__)

    try:
        config = Config.load()
    except ConfigurationError as exc:
        # Fail fast and loudly: never start the server with invalid config.
        logging.basicConfig(level=logging.ERROR)
        logging.getLogger(__name__).error(str(exc))
        raise

    configure_logging(config.log_level)
    app.secret_key = config.flask_secret_key
    app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024  # 1 MB request body cap

    explainer_service = CodeExplainerService(config=config)

    @app.get("/")
    def index() -> str:
        return render_template("index.html")

    @app.get("/healthz")
    def healthz() -> Response:
        return jsonify({"status": "ok"})

    @app.post("/api/explain")
    def explain() -> tuple[Response, int] | Response:
        payload = request.get_json(silent=True) or {}
        code = (payload.get("code") or "").strip()
        language_hint = (payload.get("language") or "").strip()

        validation_error = _validate_code(code, config.max_code_length)
        if validation_error:
            return jsonify({"error": validation_error}), 400

        try:
            analysis = explainer_service.analyze_code(code=code, language_hint=language_hint)
            return jsonify(analysis.model_dump())
        except Exception:
            logger.exception("Structured analysis failed")
            return jsonify({"error": "Failed to analyze the code. Please try again."}), 502

    @app.post("/api/explain/stream")
    def explain_stream() -> Response:
        payload = request.get_json(silent=True) or {}
        code = (payload.get("code") or "").strip()
        language = (payload.get("language") or "auto-detected").strip()

        validation_error = _validate_code(code, config.max_code_length)
        if validation_error:
            return jsonify({"error": validation_error}), 400

        def event_stream():
            try:
                for chunk in explainer_service.stream_narrative_explanation(code, language):
                    data = json.dumps({"delta": chunk})
                    yield f"data: {data}\n\n"
                yield "event: done\ndata: {}\n\n"
            except Exception as exc:  # noqa: BLE001 - must surface to the client, not crash the worker
                logger.exception("Streaming explanation failed")
                error_payload = json.dumps({"error": str(exc)})
                yield f"event: error\ndata: {error_payload}\n\n"

        return Response(
            stream_with_context(event_stream()),
            mimetype="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
                "Connection": "keep-alive",
            },
        )

    @app.errorhandler(413)
    def too_large(_exc: Exception) -> tuple[Response, int]:
        return jsonify({"error": "Request too large."}), 413

    @app.errorhandler(404)
    def not_found(_exc: Exception) -> tuple[Response, int]:
        return jsonify({"error": "Not found."}), 404

    @app.errorhandler(500)
    def server_error(_exc: Exception) -> tuple[Response, int]:
        logger.exception("Unhandled server error")
        return jsonify({"error": "Internal server error."}), 500

    return app


def _validate_code(code: str, max_length: int) -> Optional[str]:
    """Returns an error message string if the submitted code is invalid, else None."""
    if not code:
        return "No code was submitted."
    if len(code) > max_length:
        return f"Code is too long. Maximum allowed length is {max_length} characters."
    return None


app = create_app()

if __name__ == "__main__":
    cfg = Config.load()
    app.run(host=cfg.flask_host, port=cfg.flask_port, debug=cfg.flask_debug)
