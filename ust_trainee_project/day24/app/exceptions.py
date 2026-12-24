
class TraineeError(Exception):
    """Base exception for trainee-related errors."""


class RecordFormatError(TraineeError):
    """Raised when the request data is missing or invalid."""


class ScoreRangeError(TraineeError):
    """Raised when a trainee score is outside the allowed range."""

    def __init__(self, value):
        super().__init__(f"Score must be between 0 and 100, got {value}")
        self.value = value


class TraineeNotFoundError(TraineeError):
    """Raised when a trainee does not exist."""
