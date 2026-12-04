from unittest.mock import Mock, patch

import pytest
import requests

from api.client import DEFAULT_TIMEOUT, DEFAULT_URL, fetch_public_json


def install_fake_get(monkeypatch, response):
    calls = {}

    def fake_get(url, params=None, timeout=None):
        calls["url"] = url
        calls["params"] = params
        calls["timeout"] = timeout
        return response

    monkeypatch.setattr("api.client.requests.get", fake_get)
    return calls


class FakeResponse:
    def __init__(self, data):
        self.data = data
        self.status_checked = False

    def raise_for_status(self):
        self.status_checked = True

    def json(self):
        return self.data


def test_fetch_public_json_returns_parsed_data(monkeypatch):
    response = FakeResponse({"id": 1, "title": "hello"})
    calls = install_fake_get(monkeypatch, response)

    data = fetch_public_json(
        "https://example.test/post",
        timeout=2.5,
        params={"id": 1},
    )

    assert data == {"id": 1, "title": "hello"}
    assert response.status_checked is True
    assert calls == {
        "url": "https://example.test/post",
        "params": {"id": 1},
        "timeout": 2.5,
    }


def test_fetch_public_json_uses_default_url_and_timeout(monkeypatch):
    response = FakeResponse({"id": 1, "title": "hello"})
    calls = install_fake_get(monkeypatch, response)

    fetch_public_json()

    assert calls["url"] == DEFAULT_URL
    assert calls["timeout"] == DEFAULT_TIMEOUT
    assert calls["params"] is None


def test_fetch_public_json_propagates_http_errors(monkeypatch):
    class BrokenResponse:
        def raise_for_status(self):
            raise requests.HTTPError("500 Server Error")

        def json(self):
            raise AssertionError("json() should not be called")

    install_fake_get(monkeypatch, BrokenResponse())

    with pytest.raises(requests.HTTPError):
        fetch_public_json()


def test_fetch_public_json_propagates_invalid_json(monkeypatch):
    class InvalidJsonResponse:
        def raise_for_status(self):
            return None

        def json(self):
            raise ValueError("invalid json")

    install_fake_get(monkeypatch, InvalidJsonResponse())

    with pytest.raises(ValueError):
        fetch_public_json()


def test_fetch_public_json_with_mock_patch() -> None:
    fake_response = Mock()
    fake_response.json.return_value = {"id": 3, "title": "mocked"}

    with patch("api.client.requests.get", return_value=fake_response) as mock_get:
        data = fetch_public_json()

    assert data == {"id": 3, "title": "mocked"}
    mock_get.assert_called_once_with(
        DEFAULT_URL,
        params=None,
        timeout=DEFAULT_TIMEOUT,
    )


@pytest.mark.parametrize(
    "error_exc",
    [
        requests.exceptions.Timeout("timed out"),
        requests.exceptions.ConnectionError("network unreachable"),
    ],
)
def test_fetch_public_json_network_failures(error_exc) -> None:
    with patch("api.client.requests.get", side_effect=error_exc):
        with pytest.raises(requests.exceptions.RequestException):
            fetch_public_json()
