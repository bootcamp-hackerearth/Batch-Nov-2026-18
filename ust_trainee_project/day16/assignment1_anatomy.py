"""
Day 16 - Assignment 1: Reading Request and Response Anatomy
Study Notes Reference: Sections 1 and 4
"""

import requests


def inspect_get_anatomy() -> None:
    """Task 1: Make a GET request and label every part of the HTTP request and response."""
    url = "https://jsonplaceholder.typicode.com/posts/1"
    resp = requests.get(url, timeout=5)

    print("=" * 60)
    print("TASK 1: HTTP REQUEST & RESPONSE ANATOMY")
    print("=" * 60)

    # --- OUTGOING REQUEST ANATOMY ---
    print(f"[REQUEST - Method]  : {resp.request.method}")
    print(f"[REQUEST - URL/Path]: {resp.request.url}")
    print(f"[REQUEST - Headers] : {dict(resp.request.headers)}")
    print(f"[REQUEST - Body]    : {resp.request.body}")  # None for GET

    print("-" * 60)

    # --- INCOMING RESPONSE ANATOMY ---
    print(f"[RESPONSE - Status Line]: {resp.status_code} {resp.reason}")
    print(f"[RESPONSE - Headers]    : {dict(resp.headers)}")
    print(f"[RESPONSE - Body]       : {resp.json()}")


def compare_post_headers() -> None:
    """Task 2 & 3: Compare Content-Type headers between json= and data= payloads."""
    url = "https://jsonplaceholder.typicode.com/posts"
    payload = {"title": "HTTP Anatomy", "body": "Testing headers", "userId": 1}

    resp_json = requests.post(url, json=payload, timeout=5)
    resp_data = requests.post(url, data=payload, timeout=5)

    print("\n" + "=" * 60)
    print("TASK 2 & 3: HEADERS & CONTENT-TYPE COMPARISON")
    print("=" * 60)

    ct_json = resp_json.request.headers.get("Content-Type")
    ct_data = resp_data.request.headers.get("Content-Type")

    print(f"POST with json= -> Outgoing Content-Type: {ct_json}")
    print(f"POST with data= -> Outgoing Content-Type: {ct_data}")
    print(f"Response Content-Type header           : {resp_json.headers.get('Content-Type')}")

    # Task 2 Observation (Comment):
    # Using `json=payload` automatically serializes the Python dict to a JSON string and sets
    # `Content-Type: application/json`.
    # Using `data=payload` form-encodes the dict and sets `Content-Type: application/x-www-form-urlencoded`
    # (or omits/alters JSON media type if raw bytes/strings are passed), causing JSON-only servers
    # like Flask's `request.get_json()` to fail or return None.

    # Task 3 Observation (Comment):
    # - The single response header that tells us the body's format on the way back is `Content-Type`
    #   (e.g., 'application/json; charset=utf-8').
    # - The request header that tells the server what format WE want back is `Accept`
    #   (e.g., 'Accept: application/json').


def stretch_content_negotiation() -> None:
    """Stretch Task: Test Accept header with application/xml against JSONPlaceholder."""
    url = "https://jsonplaceholder.typicode.com/posts/1"
    resp = requests.get(url, headers={"Accept": "application/xml"}, timeout=5)

    print("\n" + "=" * 60)
    print("STRETCH: CONTENT NEGOTIATION (Accept: application/xml)")
    print("=" * 60)
    print(f"Sent Accept Header     : {resp.request.headers.get('Accept')}")
    print(f"Status Code Returned   : {resp.status_code}")
    print(f"Returned Content-Type  : {resp.headers.get('Content-Type')}")

    # Stretch Explanation (Comment):
    # JSONPlaceholder ignores the `Accept: application/xml` header and still returns `200 OK`
    # with `Content-Type: application/json; charset=utf-8` because it only supports JSON.
    # Under strict HTTP content negotiation, a server that cannot produce any media type listed
    # in the client's `Accept` header should return `406 Not Acceptable` (or fall back to a
    # default representation if configured to ignore strict negotiation).


# Reflection Answer:
# Printing `resp.request` before `resp` lets you inspect the exact wire-level request that
# `requests` actually constructed and transmitted—including resolved URLs/query parameters,
# serialized body format, and auto-generated headers like `Content-Type` and `Content-Length`.
# When an API call fails, this immediately rules out client-side serialization bugs (such as
# sending form-encoded `data=` instead of `json=`, missing `Authorization` headers, or malformed
# query strings) before blaming the server.


if __name__ == "__main__":
    inspect_get_anatomy()
    compare_post_headers()
    stretch_content_negotiation()
