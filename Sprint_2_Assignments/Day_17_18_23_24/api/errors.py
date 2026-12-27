
from flask import Flask, jsonify

from api.exceptions import (
    TraineeError,
    TraineeNotFoundError,
    TraineeUnprocessableError,
    TraineeValidationError,
)


def error_envelope(message: str, status_code: int):
    """Build the Day 18 JSON error envelope with the given HTTP status."""
    body = {"status": "error", "data": None, "message": message}
    return jsonify(body), status_code


def register_error_handlers(app: Flask) -> None:
    """Attach every global error handler to `app`."""

    # -----------------------------------------------------------------------
    # HTTP-level handlers
    # -----------------------------------------------------------------------
    @app.errorhandler(404)
    def handle_not_found(error):
        """Unknown URL (or a route raising werkzeug NotFound)."""
        # Deliberately generic: the client learns the URL is wrong, not the
        # internal route table or any HTML error page.
        return error_envelope("The requested URL was not found.", 404)

    @app.errorhandler(500)
    def handle_internal_server_error(error):
        """Any unhandled exception that reached Flask's error machinery."""
        # Flask has already logged the real traceback server-side. The client
        # gets a fixed message: exception text, SQL, file paths never leak.
        return error_envelope("An internal server error occurred.", 500)

    # -----------------------------------------------------------------------
    # TraineeError hierarchy - one specific handler per subclass
    # -----------------------------------------------------------------------
    # Flask picks the most specific handler by walking the raised exception's
    # MRO, so a TraineeNotFoundError reaches handle_trainee_not_found, not the
    # base-class handler below, regardless of registration order.
    @app.errorhandler(TraineeValidationError)
    def handle_trainee_validation(error: TraineeValidationError):
        return error_envelope(error.message, error.status_code)   # 400

    @app.errorhandler(TraineeNotFoundError)
    def handle_trainee_not_found(error: TraineeNotFoundError):
        return error_envelope(error.message, error.status_code)   # 404

    @app.errorhandler(TraineeUnprocessableError)
    def handle_trainee_unprocessable(error: TraineeUnprocessableError):
        return error_envelope(error.message, error.status_code)   # 422

    # -----------------------------------------------------------------------
    # Base-class fallback: any other TraineeError (bare base class or a new
    # subclass that has not been given a dedicated handler yet).
    # -----------------------------------------------------------------------
    @app.errorhandler(TraineeError)
    def handle_trainee_error(error: TraineeError):
        return error_envelope(error.message, error.status_code)   # 500 by default
