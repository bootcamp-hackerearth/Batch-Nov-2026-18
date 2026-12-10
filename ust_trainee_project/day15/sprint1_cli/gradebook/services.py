
import logging
from typing import Any

import requests


logger = logging.getLogger(__name__)

API_URL = "https://jsonplaceholder.typicode.com/users"


def fetch(trainee_id: int) -> dict[str, Any] | None:
    """Fetch sample user data from a public API."""

    url = f"{API_URL}/{trainee_id}"

    try:
        response = requests.get(url, timeout=5)

        # Raise an exception for HTTP errors such as 404
        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            logger.error("Unexpected API response for ID %s", trainee_id)
            return None

        return data

    except requests.exceptions.Timeout:
        logger.error("API request timed out for ID %s", trainee_id)

    except requests.exceptions.ConnectionError:
        logger.error("Could not connect to the API")

    except requests.exceptions.HTTPError as exc:
        logger.error("HTTP error while fetching ID %s: %s", trainee_id, exc)

    except requests.exceptions.RequestException as exc:
        logger.error("Request failed: %s", exc)

    return None
