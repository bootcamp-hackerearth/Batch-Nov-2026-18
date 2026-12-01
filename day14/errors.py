class GradebookError(Exception):
    """Base gradebook error."""


class RecordFormatError(GradebookError):
    """Badly formatted record line."""


class ScoreRangeError(GradebookError):
    """Score outside 0-100."""

    def __init__(self, value: int) -> None:
        self.value = value
        super().__init__(f'score must be 0-100, got {value}')
