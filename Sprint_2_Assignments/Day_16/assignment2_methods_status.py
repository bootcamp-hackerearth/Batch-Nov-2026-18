import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5


def show_idempotency(post_id: int = 1) -> None:
    """Task 1: prove idempotency by observing repeated requests."""
    # --- GET twice: idempotent ---
    get_first = requests.get(f"{BASE_URL}/posts/{post_id}", timeout=TIMEOUT)
    get_second = requests.get(f"{BASE_URL}/posts/{post_id}", timeout=TIMEOUT)
    get_first.raise_for_status()
    get_second.raise_for_status()

    print(f"GET  #1 -> {get_first.status_code} {get_first.json()}")
    print(f"GET  #2 -> {get_second.status_code} {get_second.json()}")
    print(f"GET  responses identical? {get_first.json() == get_second.json()}")
    # Two GETs of the same URL return the same representation and leave the
    # server's state untouched: GET is idempotent (and safe).

    # --- POST twice: NOT idempotent ---
    payload = {"title": "Same title", "body": "Same body", "userId": 1}
    post_first = requests.post(f"{BASE_URL}/posts", json=payload, timeout=TIMEOUT)
    post_second = requests.post(f"{BASE_URL}/posts", json=payload, timeout=TIMEOUT)
    post_first.raise_for_status()
    post_second.raise_for_status()

    first_id = post_first.json()["id"]
    second_id = post_second.json()["id"]
    print(f"POST #1 -> {post_first.status_code} returned id={first_id}")
    print(f"POST #2 -> {post_second.status_code} returned id={second_id}")
    print(f"POST returned the same id? {first_id == second_id}")
    # Two different ids would prove POST is not idempotent: the second request
    # would have created a second resource on the server. JSONPlaceholder is a
    # stateless sandbox, so both POSTs come back with the same echoed id (101)
    # and nothing is persisted; on a real API the ids would differ (e.g. 101
    # then 102) and that difference is the proof of non-idempotency.


def show_status_codes() -> list[int]:
    """Task 2: trigger real responses and label family + meaning."""
    seen: list[int] = []

    def report(label: str, resp: requests.Response, meaning: str) -> None:
        family = f"{resp.status_code // 100}xx"
        print(
            f"{resp.status_code} {family:<4} {label:<34} -> {meaning}"
        )
        seen.append(resp.status_code)

    existing = requests.get(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
    report("GET /posts/1", existing, "OK - existing resource")

    created = requests.post(
        f"{BASE_URL}/posts",
        json={"title": "New", "body": "Created", "userId": 1},
        timeout=TIMEOUT,
    )
    report("POST /posts", created, "Created - resource was created")

    missing = requests.get(f"{BASE_URL}/posts/999999999", timeout=TIMEOUT)
    report("GET /posts/999999999", missing, "Not Found - id does not exist")

    malformed = requests.request("TRACE", f"{BASE_URL}/posts", timeout=TIMEOUT)
    report(
        "TRACE /posts",
        malformed,
        "Method Not Allowed - malformed/unsupported method",
    )

    # Bonus 5xx so classify_status() can exercise its 'server error' branch:
    # a body that is not valid JSON despite declaring application/json.
    broken_json = requests.post(
        f"{BASE_URL}/posts",
        data="{not valid json",
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    report(
        "POST /posts (malformed JSON body)",
        broken_json,
        "Internal Server Error - server could not parse body",
    )

    return seen


def classify_status(code: int) -> str:
    """Map a status code's first digit to a coarse family name."""
    if 200 <= code <= 299:
        return "success"
    if 400 <= code <= 499:
        return "client error"
    if 500 <= code <= 599:
        return "server error"
    return "unknown"


def main() -> None:
    show_idempotency()
    print()
    triggered = show_status_codes()
    print()
    print("classify_status() checks:")
    for code in triggered:
        print(f"classify_status({code}) --> {classify_status(code)!r}")
    print(f"classify_status(301) --> {classify_status(301)!r}")


if __name__ == "__main__":
    main()
