
from unittest.mock import Mock, patch

import requests

from gradebook.services import fetch


@patch("gradebook.services.requests.get")
def test_fetch_success(mock_get):
    mock_response = Mock()

    mock_response.json.return_value = {
        "id": 1,
        "name": "Leanne Graham",
        "email": "Sincere@april.biz",
        "address": {
            "city": "Gwenborough"
        }
    }

    mock_get.return_value = mock_response

    result = fetch(1)

    mock_get.assert_called_once()

    assert result is not None
    assert result["name"] == "Leanne Graham"
    assert result["email"] == "Sincere@april.biz"


@patch("gradebook.services.requests.get")
def test_fetch_timeout(mock_get):
    mock_get.side_effect = requests.exceptions.Timeout

    result = fetch(1)

    assert result is None


@patch("gradebook.services.requests.get")
def test_fetch_connection_error(mock_get):
    mock_get.side_effect = requests.exceptions.ConnectionError

    result = fetch(1)

    assert result is None


@patch("gradebook.services.requests.get")
def test_fetch_http_error(mock_get):
    mock_response = Mock()

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("404 Not Found")
    )

    mock_get.return_value = mock_response

    result = fetch(9999)

    assert result is None


@patch("gradebook.services.requests.get")
def test_fetch_unexpected_response(mock_get):
    mock_response = Mock()

    # API returns a list instead of a dictionary
    mock_response.json.return_value = ["unexpected", "data"]

    mock_get.return_value = mock_response

    result = fetch(1)

    assert result is None


@patch("gradebook.services.requests.get")
def test_fetch_general_request_exception(mock_get):
    mock_get.side_effect = requests.exceptions.RequestException(
        "Unexpected request failure"
    )

    result = fetch(1)

    assert result is None
