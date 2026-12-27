"""TraineeError hierarchy (recreated from Day 12) - domain exceptions.

Routes raise these instead of building error responses by hand. Each class
carries the HTTP status code that fits the failure, and api/errors.py maps the
classes to JSON responses in one central place. Adding a new failure kind is
therefore "write a subclass, pick a status_code" - no route needs to know how
an error is serialised.

Hierarchy:
    TraineeError                  base (unclassified -> 500)
    |-- TraineeValidationError    400 Bad Request
    |-- TraineeNotFoundError      404 Not Found
    `-- TraineeUnprocessableError 422 Unprocessable Content

    400 = the request is malformed / missing required fields
    404 = the addressed trainee does not exist
    422 = the request is well-formed JSON, but the values cannot be processed
          (semantically invalid, e.g. violates a business rule)
"""


class TraineeError(Exception):
    """Base class for every trainee-domain error.

    Attributes:
        status_code:     HTTP status the global handler will use.
        default_message: fallback message when none is supplied.
        message:         the human-readable text placed in the JSON envelope.

    Subclasses normally just override status_code and default_message. A
    caller can still pass a specific message (routes do this to keep the exact
    wording they used before the refactor) or override status_code per
    instance.
    """

    status_code = 500
    default_message = "A trainee error occurred."

    def __init__(self, message: str | None = None, status_code: int | None = None):
        self.message = message if message is not None else self.default_message
        if status_code is not None:
            self.status_code = status_code
        super().__init__(self.message)


class TraineeValidationError(TraineeError):
    """400 Bad Request - missing fields or values of the wrong shape/range."""

    status_code = 400
    default_message = "Invalid trainee data."


class TraineeNotFoundError(TraineeError):
    """404 Not Found - no trainee exists with the requested id."""

    status_code = 404
    default_message = "Trainee not found."


class TraineeUnprocessableError(TraineeError):
    """422 Unprocessable Content - valid JSON that fails a semantic rule."""

    status_code = 422
    default_message = "Trainee request cannot be processed."
