from unittest.mock import Mock, patch

import requests

from services import API_BASE, create_post, get_user, retry


def test_get_user_success() -> None:
    fake = Mock()
    fake.json.return_value = {'id': 3, 'name': 'Alice'}
    with patch('services.requests.get', return_value=fake) as mock_get:
        assert get_user(3) == {'id': 3, 'name': 'Alice'}
    mock_get.assert_called_once()


def test_get_user_timeout() -> None:
    with patch('services.requests.get', side_effect=requests.exceptions.Timeout):
        assert get_user(3) is None


def test_get_user_connection_error() -> None:
    with patch('services.requests.get', side_effect=requests.exceptions.ConnectionError):
        assert get_user(3) is None


def test_get_user_http_error() -> None:
    fake = Mock(status_code=404)
    fake.raise_for_status.side_effect = requests.exceptions.HTTPError(response=fake)
    with patch('services.requests.get', return_value=fake):
        assert get_user(9999) is None


def test_create_post_calls_session() -> None:
    fake = Mock()
    fake.json.return_value = {'id': 101, 'title': 'Hello'}
    with patch('services.session.post', return_value=fake) as mock_post:
        assert create_post('Hello', 'World', 1) == {'id': 101, 'title': 'Hello'}
    mock_post.assert_called_once_with(
        f'{API_BASE}/posts',
        json={'title': 'Hello', 'body': 'World', 'userId': 1},
        timeout=5,
    )


def test_retry_after_timeout() -> None:
    fake = Mock()
    fake.json.return_value = {'id': 3, 'name': 'Alice'}
    wrapped = retry(attempts=2)(get_user)
    with patch('services.requests.get', side_effect=[requests.exceptions.Timeout, fake]) as mock_get:
        assert wrapped(3) == {'id': 3, 'name': 'Alice'}
    assert mock_get.call_count == 2


# Initial coverage (before `test_get_user_http_error`):
#   gradebook.py  96%  Missing: 29
#   services.py   78%  Missing: 25, 41-45
#   TOTAL         85%
#
# Improved coverage (after adding `test_get_user_http_error`):
#   gradebook.py  96%  Missing: 29
#   services.py   93%  Missing: 25, 44-45
#   TOTAL         94%
#
# Final coverage: 94% total; next I would cover the `RequestException` fallback (lines 44-45).
#
# Reflection:
# 1) Classroom or demo Wi-Fi dropping out will not break the test run.
# 2) External API rate limits or jsonplaceholder server outages cannot cause flaky failures.
