"""Day 12 custom exception hierarchy wired to HTTP status codes (Day 24)."""


class TraineeError(Exception):
    """Base exception for every domain error raised by the Trainee API."""


class RecordFormatError(TraineeError):
    """Malformed JSON or missing/invalid payload structure (400)."""


class ScoreRangeError(TraineeError):
    """Score outside allowed 0-100 range (422)."""

    def __init__(self, value: object) -> None:
        super().__init__(f'score must be an integer between 0 and 100, got {value!r}')
        self.value = value


class TraineeNotFoundError(TraineeError):
    """Requested trainee record does not exist (404)."""


class BatchNotFoundError(TraineeError):
    """Requested batch record does not exist (404)."""
