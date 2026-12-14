class GradebookError(ValueError):
    """Base class for gradebook errors."""


class RecordFormatError(GradebookError):
    """A line could not be parsed into a record."""


class ScoreRangeError(GradebookError):
    """A score was outside the allowed 0-100 range."""

    def __init__(self, value: int) -> None:
        super().__init__(f"score must be 0-100, got {value}")
        self.value = value
        self.payload = value
