import logging

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5
logger = logging.getLogger(__name__)
session = requests


def fetch(trainee_id: int) -> dict | None:
    try:
        response = session.get(f"{BASE_URL}/users/{trainee_id}", timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.HTTPError as exc:
        status = getattr(exc.response, "status_code", "unknown")
        logger.error("fetch(%s) failed: HTTP %s", trainee_id, status)
    except requests.Timeout:
        logger.error("fetch(%s) failed: request timed out", trainee_id)
    except requests.ConnectionError:
        logger.error("fetch(%s) failed: connection error", trainee_id)
    except requests.RequestException as exc:
        logger.error("fetch(%s) failed: %s", trainee_id, exc)
    except ValueError as exc:
        logger.error("fetch(%s) failed: invalid JSON: %s", trainee_id, exc)
    return None
