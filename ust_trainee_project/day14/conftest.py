"""Shared pytest fixtures for Day 14 gradebook tests."""

from pathlib import Path
import sys
import pytest

DAY13_DIR = Path(__file__).resolve().parent.parent / "day13"
if str(DAY13_DIR) not in sys.path:
    sys.path.insert(0, str(DAY13_DIR))

from assignment2_dataclasses import TraineeRecord  # noqa: E402

# Stretch note: pytest automatically discovers `conftest.py` in `day14/` (or parent
# directories) and injects matching fixture names as test function arguments with
# zero explicit imports in test files.


@pytest.fixture
def roster() -> list[TraineeRecord]:
    """Return a sample roster of TraineeRecord instances."""
    return [
        TraineeRecord("Alice", 92, tags=["python", "api"]),
        TraineeRecord("Bob", 55, tags=["python"]),
        TraineeRecord("Charlie", 81, tags=["sql"]),
    ]


@pytest.fixture
def scores_file(tmp_path: Path) -> Path:
    """Create a temporary scores file in pytest's isolated `tmp_path` directory."""
    file_path = tmp_path / "scores.txt"
    file_path.write_text("alice: 92\nBOB: 55\ncharlie: 81\n", encoding="utf-8")
    return file_path