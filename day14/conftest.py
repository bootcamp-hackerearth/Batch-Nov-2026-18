from pathlib import Path

import pytest

from assignment2_dataclasses import TraineeRecord


# pytest auto-discovers conftest.py in this folder and injects fixtures by parameter name.
@pytest.fixture
def roster() -> list[TraineeRecord]:
    return [TraineeRecord('Alice', 92), TraineeRecord('Bob', 55), TraineeRecord('Charlie', 78)]


@pytest.fixture
def scores_file(tmp_path: Path) -> Path:
    file = tmp_path / 'scores.txt'
    file.write_text('alice:92\nbob:55\n')
    return file
