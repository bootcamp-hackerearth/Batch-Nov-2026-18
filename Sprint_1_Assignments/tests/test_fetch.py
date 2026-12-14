import logging
from unittest import mock

import pytest
import requests

import gradebook.services as services


def test_fetch_returns_json_on_success(caplog):
    response = mock.Mock()
    response.json.return_value = {"id": 3, "name": "Alice"}

    with mock.patch.object(services.session, "get", return_value=response) as get:
        result = services.fetch(3)

    assert result == {"id": 3, "name": "Alice"}
    get.assert_called_once_with(
        "https://jsonplaceholder.typicode.com/users/3", timeout=5
    )
    response.raise_for_status.assert_called_once()


@pytest.mark.parametrize(
    "error",
    [requests.Timeout("slow"), requests.ConnectionError("down")],
)
def test_fetch_returns_none_on_network_failures(error, caplog):
    with mock.patch.object(services.session, "get", side_effect=error):
        with caplog.at_level(logging.ERROR):
            result = services.fetch(3)

    assert result is None
    assert "fetch(3) failed" in caplog.text


def test_fetch_returns_none_on_http_error(caplog):
    error = requests.HTTPError("404")
    error.response = mock.Mock(status_code=404)

    with mock.patch.object(services.session, "get", side_effect=error):
        with caplog.at_level(logging.ERROR):
            result = services.fetch(3)

    assert result is None
    assert "HTTP 404" in caplog.text


def test_fetch_returns_none_on_generic_request_error(caplog):
    with mock.patch.object(
        services.session, "get", side_effect=requests.RequestException("boom")
    ):
        with caplog.at_level(logging.ERROR):
            result = services.fetch(3)

    assert result is None
    assert "fetch(3) failed" in caplog.text


def test_fetch_returns_none_on_invalid_json(caplog):
    response = mock.Mock()
    response.json.side_effect = ValueError("bad json")

    with mock.patch.object(services.session, "get", return_value=response):
        with caplog.at_level(logging.ERROR):
            result = services.fetch(3)

    assert result is None
    assert "invalid JSON" in caplog.text
