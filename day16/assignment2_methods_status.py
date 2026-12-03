from typing import Any

import requests

BASE_URL = 'https://jsonplaceholder.typicode.com/posts'


def classify_status(code: int) -> str:
    """Classify an HTTP status code by its first digit."""
    family = code // 100
    if family == 2:
        return 'success'
    if family == 4:
        return 'client error'
    if family == 5:
        return 'server error'
    return 'unknown'


def would_retry(method: str, status_code: int) -> bool:
    """Return True only when an automatic retry is safe for this method and status."""
    verb = method.upper()
    # 1. Never retry POST automatically: POST is not idempotent and can create duplicates.
    if verb == 'POST':
        return False
    # 2. Never retry 4xx client errors: the request itself is wrong, so retrying repeats the error.
    if 400 <= status_code < 500:
        return False
    # 3. Safe to retry idempotent methods (GET, PUT, DELETE) on 5xx server failures.
    return verb in {'GET', 'PUT', 'DELETE'} and 500 <= status_code < 600


def main() -> None:
    # 1. Idempotency check: GET twice vs POST twice
    g1 = requests.get(f'{BASE_URL}/1', timeout=5)
    g2 = requests.get(f'{BASE_URL}/1', timeout=5)
    print('GET twice identical?:', g1.json() == g2.json())
    # Both GET calls return the exact same data and leave server state unchanged (idempotent).

    body: dict[str, Any] = {'title': 'Idempotency Check', 'body': 'Same payload', 'userId': 1}
    p1 = requests.post(BASE_URL, json=body, timeout=5)
    p2 = requests.post(BASE_URL, json=body, timeout=5)
    print('POST 1 id:', p1.json().get('id'), '| POST 2 id:', p2.json().get('id'))
    # Note: A real REST server creates two separate records with two different IDs, proving POST
    # is NOT idempotent (jsonplaceholder mocks creation so both fake responses return id=101).

    # 2. Trigger four different status codes
    checks = [
        ('200 OK (existing resource)', requests.get(f'{BASE_URL}/1', timeout=5).status_code),
        ('201 Created (successful POST)', p1.status_code),
        ('404 Not Found (missing resource)', requests.get(f'{BASE_URL}/99999', timeout=5).status_code),
        ('400 Bad Request (malformed request)', requests.get('https://httpbin.org/status/400', timeout=5).status_code),
    ]

    print('\nStatus Code Checks:')
    for label, code in checks:
        print(f'  {code} -> {label} | family={classify_status(code)}')

    # Stretch quick check
    print('\nRetry check (GET, 503):', would_retry('GET', 503))
    print('Retry check (POST, 503):', would_retry('POST', 503))
    print('Retry check (GET, 404):', would_retry('GET', 404))


if __name__ == '__main__':
    main()

# Reflection:
# Retrying every failed request three times is dangerous for POST because POST is not
# idempotent. If the first POST actually reached the server and timed out on the way back,
# retrying it creates duplicate records (such as two orders or two user accounts).
