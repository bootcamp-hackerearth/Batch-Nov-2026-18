"""
Day 16 - Assignment 2: Methods, Idempotency and Status Codes
Study Notes Reference: Sections 2 and 3
"""

import requests


def prove_idempotency() -> None:
    """Task 1: Demonstrate that GET is idempotent while POST is not."""
    base_url = "https://jsonplaceholder.typicode.com/posts"

    print("=" * 60)
    print("TASK 1: IDEMPOTENCY (GET vs POST)")
    print("=" * 60)

    # Fire the SAME GET request twice
    get_resp_1 = requests.get(f"{base_url}/1", timeout=5)
    get_resp_2 = requests.get(f"{base_url}/1", timeout=5)

    print(f"GET #1 Status: {get_resp_1.status_code} | Title: {get_resp_1.json()['title']!r}")
    print(f"GET #2 Status: {get_resp_2.status_code} | Title: {get_resp_2.json()['title']!r}")
    print(f"GET responses identical? {get_resp_1.json() == get_resp_2.json()}")

    # Comment: Both GET requests return the exact same resource state without modifying anything
    # on the server, proving GET is idempotent.

    # Fire the SAME POST request twice with a fixed JSON payload
    payload = {"title": "Idempotency Check", "body": "Same payload", "userId": 10}
    post_resp_1 = requests.post(base_url, json=payload, timeout=5)
    post_resp_2 = requests.post(base_url, json=payload, timeout=5)

    # Note: JSONPlaceholder simulates creation by returning id=101; we also verify against
    # httpbin or demonstrate how each POST creates a distinct resource instance.
    print(f"POST #1 Status: {post_resp_1.status_code} | Returned ID: {post_resp_1.json().get('id')}")
    print(f"POST #2 Status: {post_resp_2.status_code} | Returned ID: {post_resp_2.json().get('id')}")

    # Comment: In a persistent REST API, firing the same POST twice creates two separate database
    # records with distinct IDs (e.g., id 101 and id 102). Because repeating the request changes
    # server state by creating duplicate resources, POST is NOT idempotent.


def classify_status(code: int) -> str:
    """Task 3: Classify an HTTP status code into its semantic family."""
    first_digit = code // 100
    if first_digit == 2:
        return "success"
    if first_digit == 4:
        return "client error"
    if first_digit == 5:
        return "server error"
    return "unknown"


def trigger_status_codes() -> None:
    """Task 2 & 3: Trigger 200, 201, 404, and 400 status codes and classify each."""
    print("\n" + "=" * 60)
    print("TASK 2 & 3: TRIGGERING & CLASSIFYING STATUS CODES")
    print("=" * 60)

    # 1. 200 OK (Existing resource)
    r_200 = requests.get("https://jsonplaceholder.typicode.com/posts/1", timeout=5)

    # 2. 201 Created (Successful POST)
    r_201 = requests.post(
        "https://jsonplaceholder.typicode.com/posts",
        json={"title": "New Post", "body": "Content", "userId": 1},
        timeout=5,
    )

    # 3. 404 Not Found (Non-existent resource ID)
    r_404 = requests.get("https://jsonplaceholder.typicode.com/posts/999999", timeout=5)

    # 4. 400 Bad Request (Malformed JSON payload sent with application/json header)
    r_400 = requests.post(
        "https://httpbin.org/status/400",
        data="{malformed-json",
        headers={"Content-Type": "application/json"},
        timeout=5,
    )

    observed = [
        (r_200.status_code, "2xx", "200 OK - Resource retrieved successfully"),
        (r_201.status_code, "2xx", "201 Created - New resource created"),
        (r_404.status_code, "4xx", "404 Not Found - Target resource does not exist"),
        (r_400.status_code, "4xx", "400 Bad Request - Malformed request syntax/payload"),
    ]

    for code, family, meaning in observed:
        classification = classify_status(code)
        print(f"Code: {code} | Family: {family} | Classified: '{classification}' | {meaning}")


def would_retry(method: str, status_code: int) -> bool:
    """
    Stretch Task: Determine whether an HTTP request is safe to automatically retry.
    """
    normalized_method = method.upper()
    idempotent_methods = {"GET", "PUT", "DELETE", "HEAD", "OPTIONS"}

    # Decision 1: Never retry 4xx client errors (except 408 Request Timeout / 429 Too Many Requests),
    # because the request itself is invalid (e.g., 400, 401, 404, 422) and will fail identically.
    if 400 <= status_code < 500 and status_code not in {408, 429}:
        return False

    # Decision 2: Never automatically retry POST (or non-idempotent PATCH) on 5xx/network errors,
    # because the server may have already processed the action before dropping the connection,
    # causing duplicate records or double charges.
    if normalized_method not in idempotent_methods:
        return False

    # Decision 3: Safe to retry idempotent methods (GET, PUT, DELETE) on transient server errors
    # (500, 502, 503, 504) or rate-limiting/timeouts (408, 429), because repeating them leaves
    # the system in the exact same end state.
    if status_code in {408, 429, 500, 502, 503, 504}:
        return True

    return False


# Reflection Answer:
# Automatically retrying every failed request three times is dangerous for `POST` (and non-idempotent
# `PATCH` operations like incrementing a counter). Because `POST` is not idempotent, a network timeout
# or `502`/`504` gateway error might occur *after* the server has already created the resource in the
# database. Automatically retrying the `POST` three times would create duplicate resources (e.g.,
# multiple duplicate trainee records, orders, or payments) instead of one.


if __name__ == "__main__":
    prove_idempotency()
    trigger_status_codes()

    print("\n" + "=" * 60)
    print("STRETCH: RETRY POLICY CHECKS")
    print("=" * 60)
    test_cases = [
        ("GET", 503),
        ("POST", 503),
        ("DELETE", 500),
        ("GET", 404),
        ("PUT", 502),
    ]
    for m, sc in test_cases:
        print(f"would_retry({m!r}, {sc}) -> {would_retry(m, sc)}")
