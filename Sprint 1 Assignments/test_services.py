from unittest import mock

import pytest
import requests

import assignment4_requests as services


def test_get_user_success():
    # Arrange
    user = {"id": 3, "name": "Alice"}
    with mock.patch.object(services.session, "get") as mock_get:
        mock_get.return_value.json.return_value = user
        # Act
        result = services.get_user(3)
    # Assert
    assert result == user
    mock_get.assert_called_once()


@pytest.mark.parametrize("error", [requests.Timeout, requests.ConnectionError])
def test_get_user_failure_returns_none(error, caplog):
    # Arrange
    with mock.patch.object(services.session, "get", side_effect=error) as mock_get:
        # Act
        result = services.get_user(3)
    # Assert: no exception escapes, and the failure is logged
    assert result is None
    mock_get.assert_called_once()
    assert "get_user(3) failed" in caplog.text


def test_create_post_sends_json_payload():
    # Arrange
    payload = {"title": "Hello", "body": "World", "userId": 1}
    with mock.patch.object(services.session, "post") as mock_post:
        mock_post.return_value.json.return_value = {"id": 1, **payload}
        # Act
        result = services.create_post("Hello", "World", 1)
    # Assert the CALL, not just the return
    mock_post.assert_called_once_with(
        "https://jsonplaceholder.typicode.com/posts", json=payload, timeout=5
    )
    assert result["id"] == 1


def test_create_post_failure_returns_empty(caplog):
    # Arrange
    with mock.patch.object(services.session, "post", side_effect=requests.Timeout):
        # Act
        result = services.create_post("Hello", "World", 1)
    # Assert
    assert result == {}
    assert "create_post failed" in caplog.text


# $ pytest --cov=assignment4_requests --cov-report=term-missing
# Name                        Stmts   Miss  Cover   Missing
# ----------------------------------------------------------
# assignment4_requests.py        94     70    26%   12-56, 60-82, 108-110, 114-120, 126-136
# TOTAL                          94     70    26%
# 18 passed in 0.31s

# After test_create_post_failure_returns_empty (the 108-110 error branch):
# assignment4_requests.py        94     67    29%   12-56, 60-82, 114-120, 126-136
# TOTAL                          94     67    29%
# 19 passed in 0.34s

# Final: 29%; next I would cover get_all_users' error branch (118-120, returns []).
