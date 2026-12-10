
class GradebookError(Exception):
    """Base exception for the gradebook application."""
    pass


class RecordFormatError(GradebookError):
    """Raised when a trainee record has an invalid format."""
    pass


class ScoreRangeError(GradebookError):
    """Raised when a score is outside the allowed range."""

    def __init__(self, payload: int):
        self.payload = payload
        super().__init__(f"Score must be 0-100, got {payload}")
