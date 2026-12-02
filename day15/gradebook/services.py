import logging
import os
from typing import Any

import requests

API_BASE = os.environ.get('API_BASE', 'https://jsonplaceholder.typicode.com').rstrip('/')
log = logging.getLogger(__name__)


def fetch(trainee_id: int) -> dict[str, Any] | None:
    url = f'{API_BASE}/users/{trainee_id}'
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        data: dict[str, Any] = resp.json()
        return data
    except requests.exceptions.Timeout:
        log.error('API timed out: %s', url)
    except requests.exceptions.ConnectionError:
        log.error('API unreachable: %s', url)
    except requests.exceptions.HTTPError as e:
        code = e.response.status_code if e.response is not None else 'unknown'
        log.error('API HTTP error %s: %s', code, url)
    except requests.exceptions.RequestException:
        log.exception('HTTP failure: %s', url)
    return None
