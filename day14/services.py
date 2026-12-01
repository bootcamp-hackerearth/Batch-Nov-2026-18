from collections.abc import Callable
from functools import wraps
import logging
import os
from typing import Any

import requests

API_BASE = os.environ.get('API_BASE', 'https://jsonplaceholder.typicode.com').rstrip('/')
log = logging.getLogger(__name__)

session = requests.Session()
session.headers.update({'Accept': 'application/json'})


def retry(attempts: int = 2) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Retry a call when it returns None."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for _ in range(attempts):
                result = func(*args, **kwargs)
                if result is not None:
                    return result
            return None
        return wrapper
    return decorator


def _fetch_json(call: Callable[[], requests.Response], url: str) -> dict[str, Any] | None:
    """Run a request call, check status, and return JSON or None."""
    try:
        resp = call()
        resp.raise_for_status()
        data: dict[str, Any] = resp.json()
        return data
    except requests.exceptions.Timeout:
        log.error('API timed out: %s', url)
    except requests.exceptions.ConnectionError:
        log.error('API unreachable: %s', url)
    except requests.exceptions.HTTPError as e:
        code = e.response.status_code if e.response is not None else 'unknown'
        log.error('bad response: %s', code)
    except requests.exceptions.RequestException:
        log.exception('HTTP failure: %s', url)
    return None


def get_user(user_id: int) -> dict[str, Any] | None:
    """Fetch one user by ID."""
    url = f'{API_BASE}/users/{user_id}'
    return _fetch_json(lambda: requests.get(url, timeout=5), url)


def create_post(title: str, body: str, user_id: int) -> dict[str, Any]:
    """Create a post using the shared Session."""
    url = f'{API_BASE}/posts'
    payload: dict[str, Any] = {'title': title, 'body': body, 'userId': user_id}
    data = _fetch_json(lambda: session.post(url, json=payload, timeout=5), url)
    return data if data is not None else {}
