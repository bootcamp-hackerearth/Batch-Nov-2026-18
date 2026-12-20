"""Assignment 2: Global JSON error handlers + Day 12 exception map + IntegrityError 409."""

import logging

from flask import Flask
from flask.typing import ResponseReturnValue
from sqlalchemy.exc import IntegrityError

from api.exceptions import (
    BatchNotFoundError,
    RecordFormatError,
    ScoreRangeError,
    TraineeError,
    TraineeNotFoundError,
)
from api.responses import failure
from extensions import db

log = logging.getLogger(__name__)


def register_error_handlers(app: Flask) -> None:
    """Ensure every HTTP error and domain exception returns Day 18's JSON envelope."""

    @app.errorhandler(RecordFormatError)
    def handle_format_error(err: RecordFormatError) -> ResponseReturnValue:
        return failure(str(err), 400)

    @app.errorhandler(ScoreRangeError)
    def handle_score_range(err: ScoreRangeError) -> ResponseReturnValue:
        return failure(str(err), 422)

    @app.errorhandler(TraineeNotFoundError)
    def handle_trainee_not_found(err: TraineeNotFoundError) -> ResponseReturnValue:
        return failure(str(err), 404)

    @app.errorhandler(BatchNotFoundError)
    def handle_batch_not_found(err: BatchNotFoundError) -> ResponseReturnValue:
        return failure(str(err), 404)

    # Stretch: SQLAlchemy IntegrityError (duplicate email / missing FK) -> 409 Conflict
    @app.errorhandler(IntegrityError)
    def handle_integrity_error(_err: IntegrityError) -> ResponseReturnValue:
        db.session.rollback()
        return failure('conflict with existing record or constraint', 409)

    @app.errorhandler(TraineeError)
    def handle_trainee_error(err: TraineeError) -> ResponseReturnValue:
        log.exception('Unhandled TraineeError subtype')
        return failure(str(err), 500)

    @app.errorhandler(404)
    def not_found(_err: Exception) -> ResponseReturnValue:
        return failure('resource not found', 404)

    @app.errorhandler(500)
    def server_error(_err: Exception) -> ResponseReturnValue:
        log.exception('Unhandled server error')
        return failure('internal server error', 500)


# Observed outputs for Assignment 2:
# GET /api/v1/nonexistent-route -> 404:
#   {"data": null, "message": "resource not found", "status": "error"}
# GET /api/v1/debug-crash (deliberate unhandled ZeroDivisionError) -> 500:
#   {"data": null, "message": "internal server error", "status": "error"}
#
# Reflection:
# Without global error handlers, an unhandled exception returns Flask's HTML error/debugger page
# (starting with `<!DOCTYPE html>`). A programmatic client calling `resp.json()` immediately crashes
# with `json.JSONDecodeError` instead of handling a structured error. Registering @app.errorhandler
# guarantees every response — even unexpected crashes — keeps the JSON envelope contract.
