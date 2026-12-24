
import logging

from flask import jsonify
from sqlalchemy.exc import IntegrityError

from app.exceptions import (
    TraineeError,
    RecordFormatError,
    ScoreRangeError,
    TraineeNotFoundError,
)
from app.extensions import db

logger = logging.getLogger(__name__)


def register_error_handlers(app):

    @app.errorhandler(404)
    def handle_404(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": "resource not found"
        }), 404

    @app.errorhandler(500)
    def handle_500(error):
        logger.error("Unhandled server error: %s", error)

        return jsonify({
            "status": "error",
            "data": None,
            "message": "internal server error"
        }), 500

    @app.errorhandler(RecordFormatError)
    def handle_record_format(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 400

    @app.errorhandler(TraineeNotFoundError)
    def handle_trainee_not_found(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 404

    @app.errorhandler(ScoreRangeError)
    def handle_score_range(error):
        return jsonify({
            "status": "error",
            "data": None,
            "message": str(error)
        }), 422

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        db.session.rollback()

        return jsonify({
            "status": "error",
            "data": None,
            "message": "A record with this information already exists."
        }), 409

    @app.errorhandler(TraineeError)
    def handle_other_trainee_errors(error):
        logger.error("Unhandled trainee error: %s", error)

        return jsonify({
            "status": "error",
            "data": None,
            "message": "An unexpected trainee error occurred."
        }), 500


# ASSIGNMENT 2 REFLECTION
#
# Before global error handlers, an unhandled exception could return
# an HTML error page from Flask.
#
# An API client expecting JSON might fail when trying to parse that
# HTML response. This makes error handling inconsistent.
#
# Global error handlers solve this by returning a consistent JSON
# response for both expected and unexpected errors.
#
# Custom exceptions allow routes to raise meaningful errors without
# repeating response-building code.
#
# The global handlers convert these exceptions into the correct
# HTTP status codes.