import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5


def show_exchange_anatomy(post_id: int = 1) -> None:
    """Task 1: label every part of a real GET exchange."""
    resp = requests.get(f"{BASE_URL}/posts/{post_id}", timeout=TIMEOUT)
    resp.raise_for_status()

    print("--- request that went out ---")
    print(f"method   --> {resp.request.method}")
    print(f"url      --> {resp.request.url}")
    print("headers  -->")
    for name, value in resp.request.headers.items():
        print(f"             {name}: {value}")

    print("--- response that came back ---")
    # Status line = protocol version + status code + reason phrase. requests
    # keeps the version on the raw urllib3 response.
    print(f"status   --> HTTP/{resp.raw.version / 10:.1f} {resp.status_code} {resp.reason}")
    print("headers  -->")
    for name, value in resp.headers.items():
        print(f"             {name}: {value}")
    print(f"body     --> {resp.json()}")


def compare_post_content_types() -> None:
    """Task 2: json= vs data=, and the Content-Type each one actually sends."""
    payload = {"title": "Hello", "body": "World", "userId": 1}

    json_resp = requests.post(f"{BASE_URL}/posts", json=payload, timeout=TIMEOUT)
    json_resp.raise_for_status()
    print(
        "POST json=  Content-Type --> "
        f"{json_resp.request.headers.get('Content-Type')}"
    )

    data_resp = requests.post(f"{BASE_URL}/posts", data=payload, timeout=TIMEOUT)
    data_resp.raise_for_status()
    print(
        "POST data=  Content-Type --> "
        f"{data_resp.request.headers.get('Content-Type')}"
    )

    # Difference:
    #   json= serializes the dict to a JSON text body and sets
    #     Content-Type: application/json for you.
    #   data= with a dict URL-encodes it into title=Hello&body=World&userId=1
    #     and sets Content-Type: application/x-www-form-urlencoded.
    #   data= with a raw string sends whatever bytes you give it and leaves
    #     Content-Type out entirely (.get(...) returns None).
    # So the request line and URL look the same; only the header and the body
    # bytes differ.

    # Task 3:
    #   On the way back, the single header that told me the body's format is
    #     response Content-Type (e.g. "application/json; charset=utf-8").
    #   The header that would tell the server what format *I* wanted back, had
    #     I set it explicitly, is the request Accept header (e.g.
    #     Accept: application/json).


def main():
    show_exchange_anatomy()
    print()
    compare_post_content_types()


if __name__ == "__main__":
    main()
