from collections.abc import Callable
from functools import wraps
import logging
import os
from pathlib import Path
import time
from typing import Any

from dotenv import load_dotenv
import requests

load_dotenv(Path(__file__).parent / '.env')
API_BASE = os.environ['API_BASE'].rstrip('/')

log = logging.getLogger(__name__)

# Shared Session for the Task 2 service functions
session = requests.Session()
session.headers.update({'Accept': 'application/json'})


def timed(func: Callable[..., Any]) -> Callable[..., Any]:
    """Stretch: log how long a service call takes at DEBUG level."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        log.debug('%s took %.3fs', func.__name__, time.perf_counter() - start)
        return result
    return wrapper


def safe_request(
    method: str,
    url: str,
    timeout: float = 5,
    params: dict[str, Any] | None = None,
    payload: dict[str, Any] | None = None,
    use_session: bool = False,
) -> requests.Response | None:
    """Send an HTTP request with timeout, status check, and error logging."""
    sender = session.request if use_session else requests.request
    try:
        resp = sender(method, url, params=params, json=payload, timeout=timeout)
        resp.raise_for_status()
        return resp
    except requests.exceptions.Timeout:
        log.error('API timed out (%s)', url)
    except requests.exceptions.ConnectionError:
        log.error('API unreachable (%s)', url)
    except requests.exceptions.HTTPError as e:
        log.error('bad response: %s (%s)', e.response.status_code, url)
    except requests.exceptions.RequestException:
        log.exception('unexpected HTTP failure (%s)', url)
    return None


def run_five_verbs() -> None:
    """Task 1: test GET, GET with params, POST, PUT, DELETE and failure drill."""
    resp = safe_request('GET', f'{API_BASE}/users', timeout=5)
    if resp is not None:
        log.info('fetched %d users', len(resp.json()))

    resp = safe_request('GET', f'{API_BASE}/users', timeout=5, params={'id': 3})
    if resp is not None:
        log.info('user 3: %s', resp.json()[0]['name'])

    new_post = {'title': 'Sprint 1 done', 'body': 'Day 13', 'userId': 1}
    resp = safe_request('POST', f'{API_BASE}/posts', timeout=5, payload=new_post)
    if resp is not None:
        log.info('created post id=%s status=%d', resp.json()['id'], resp.status_code)

    updated = {'id': 1, 'title': 'Updated title', 'body': 'Day 13', 'userId': 1}
    resp = safe_request('PUT', f'{API_BASE}/posts/1', timeout=5, payload=updated)
    if resp is not None:
        log.info('updated post status=%d', resp.status_code)

    resp = safe_request('DELETE', f'{API_BASE}/posts/1', timeout=5)
    if resp is not None:
        log.info('deleted post status=%d', resp.status_code)

    # Failure drill: 404, Timeout, ConnectionError
    safe_request('GET', f'{API_BASE}/users/9999', timeout=5)
    safe_request('GET', API_BASE, timeout=0.001)
    safe_request('GET', 'https://no-such-host.invalid', timeout=5)


# Sprint 4 service mapping -> get_all()
@timed
def get_all_users() -> list[dict]:
    """Fetch all users using the shared Session."""
    resp = safe_request('GET', f'{API_BASE}/users', timeout=5, use_session=True)
    return resp.json() if resp is not None else []


# Sprint 4 service mapping -> get_one(user_id)
@timed
def get_user(user_id: int) -> dict | None:
    """Fetch one user by ID using the shared Session."""
    resp = safe_request('GET', f'{API_BASE}/users/{user_id}', timeout=5, use_session=True)
    return resp.json() if resp is not None else None


# Sprint 4 service mapping -> create(payload)
@timed
def create_post(title: str, body: str, user_id: int) -> dict:
    """Create a post using the shared Session."""
    payload = {'title': title, 'body': body, 'userId': user_id}
    resp = safe_request('POST', f'{API_BASE}/posts', timeout=5, payload=payload, use_session=True)
    return resp.json() if resp is not None else {}


if __name__ == '__main__':
    level_name = os.environ.get('LOG_LEVEL', 'INFO').upper()
    logging.basicConfig(
        level=getattr(logging, level_name, logging.INFO),
        format='%(asctime)s %(levelname)-8s %(name)s: %(message)s',
    )

    run_five_verbs()

    users = get_all_users()
    log.info('get_all_users -> %d users', len(users))

    user = get_user(1)
    log.info('get_user(1) -> %s', user['name'] if user else None)

    created = create_post('Services layer', 'Session demo', 1)
    log.info('create_post -> %s', created)


# Reflection:
# Without timeout=, requests waits forever if a server hangs or drops packets.
# That Python thread gets stuck waiting on the socket, and in a web app like Flask
# every new request that hits that dead endpoint freezes another worker until the
# whole server runs out of workers and stops responding.
