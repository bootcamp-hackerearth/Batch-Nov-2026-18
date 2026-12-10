"""Assignment 4: Mocking & Coverage over Day 13 services."""

from pathlib import Path
import sys
from unittest.mock import Mock, patch
import pytest
import requests

DAY13_DIR = Path(__file__).resolve().parent.parent / "day13"
if str(DAY13_DIR) not in sys.path:
    sys.path.insert(0, str(DAY13_DIR))

import assignment4_requests as svc  # noqa: E402


def test_get_user_success() -> None:
    # Arrange: patch where `requests.get` is USED (inside `assignment4_requests`), not globally
    fake_response = Mock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {"id": 3, "name": "Alice"}

    # Act
    with patch("assignment4_requests.requests.get", return_value=fake_response) as mock_get:
        user = svc.get_user(3)

    # Assert
    assert user == {"id": 3, "name": "Alice"}
    mock_get.assert_called_once()


@pytest.mark.parametrize(
    "exc",
    [
        requests.exceptions.Timeout("request timed out"),
        requests.exceptions.ConnectionError("connection failed"),
    ],
)
def test_get_user_network_errors_return_none(
    exc: BaseException, caplog: pytest.LogCaptureFixture
) -> None:
    # Arrange & Act: runs offline; verifies None return, logging, and no escaped exception
    with caplog.at_level("WARNING"):
        with patch("assignment4_requests.requests.get", side_effect=exc) as mock_get:
            result = svc.get_user(3)

    # Assert
    assert result is None
    mock_get.assert_called_once()
    assert caplog.text != ""


def test_create_post_verifies_url_and_payload() -> None:
    # Arrange
    fake_response = Mock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {"id": 101, "title": "Day 14", "userId": 3}
    expected_payload = {"title": "Day 14", "body": "Mocked post", "userId": 3}

    # Act
    with patch("assignment4_requests.requests.post", return_value=fake_response) as mock_post:
        created = svc.create_post("Day 14", "Mocked post", 3)

    # Assert: check the call itself (URL + json payload), not just the return value
    assert created["id"] == 101
    mock_post.assert_called_once_with(
        "https://jsonplaceholder.typicode.com/posts",
        json=expected_payload,
        timeout=5,
    )


def test_get_user_called_twice_across_retry_or_sequence() -> None:
    # Stretch: simulate failure then success and verify two calls
    ok_response = Mock()
    ok_response.raise_for_status.return_value = None
    ok_response.json.return_value = {"id": 3, "name": "Alice"}

    with patch(
        "assignment4_requests.requests.get",
        side_effect=[requests.exceptions.Timeout("timeout"), ok_response],
    ) as mock_get:
        first = svc.get_user(3)
        second = svc.get_user(3)

    assert first is None
    assert second == {"id": 3, "name": "Alice"}
    assert mock_get.call_count == 2


# Task 2.1 initial coverage table:
# <paste initial pytest --cov output here>
#
# Task 2.2 updated coverage table (after adding a test for a Missing branch):
# <paste updated pytest --cov output here>
#
# Final coverage: <XX%> — next branch to test if given ten more minutes: <describe next branch>
#
# Reflection:
# Mocking removes two review-day failure modes of live-network tests: (1) external API
# downtime, rate limits, or Wi-Fi drops breaking tests during a live demo, and (2) slow or
# non-deterministic responses that make test runs flaky.


### `day13` Import Snippet (for `day14/assignment1_generators.py`)

