import logging

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


def main() -> None:
    try:
        response = requests.get(f"{BASE_URL}/users", timeout=TIMEOUT)
        response.raise_for_status()
        logging.info("fetched %s users", len(response.json()))
    except requests.RequestException as exc:
        logging.error("GET /users failed: %s", exc)

    try:
        response = requests.get(
            f"{BASE_URL}/users", params={"id": 3}, timeout=TIMEOUT
        )
        response.raise_for_status()
        print(response.json()[0]["name"])
    except requests.RequestException as exc:
        logging.error("GET /users?id=3 failed: %s", exc)

    try:
        response = requests.post(
            f"{BASE_URL}/posts",
            json={"title": "Hello", "body": "World", "userId": 1},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        post = response.json()
        logging.info("created post id=%s status=%s", post["id"], response.status_code)
    except requests.RequestException as exc:
        logging.error("POST /posts failed: %s", exc)

    try:
        response = requests.put(
            f"{BASE_URL}/posts/1",
            json={"title": "A changed title"},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        logging.info("updated title=%s", response.json()["title"])
    except requests.RequestException as exc:
        logging.error("PUT /posts/1 failed: %s", exc)

    try:
        response = requests.delete(f"{BASE_URL}/posts/1", timeout=TIMEOUT)
        response.raise_for_status()
        logging.info("deleted status=%s", response.status_code)
    except requests.RequestException as exc:
        logging.error("DELETE /posts/1 failed: %s", exc)


def failure_drill() -> None:
    try:
        response = requests.get(f"{BASE_URL}/users/9999", timeout=TIMEOUT)
        response.raise_for_status()
    except requests.HTTPError as exc:
        logging.error("bad response: %s", exc.response.status_code)
    except requests.RequestException as exc:
        logging.error("request failed: %s", exc)

    try:
        response = requests.get(f"{BASE_URL}/users", timeout=0.001)
        response.raise_for_status()
    except requests.Timeout:
        logging.error("API timed out")
    except requests.RequestException as exc:
        logging.error("request failed: %s", exc)

    try:
        response = requests.get("https://invalid.invalid", timeout=TIMEOUT)
        response.raise_for_status()
    except requests.ConnectionError:
        logging.error("connection error: invalid host")
    except requests.RequestException as exc:
        logging.error("request failed: %s", exc)

# Task 2: a tiny services layer
session = requests.Session()
session.headers["Accept"] = "application/json"


def get_user(user_id: int) -> dict | None:
    try:
        response = session.get(f"{BASE_URL}/users/{user_id}", timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        logging.error("get_user(%s) failed: %s", user_id, exc)
        return None


def create_post(title: str, body: str, user_id: int) -> dict:
    try:
        response = session.post(
            f"{BASE_URL}/posts",
            json={"title": title, "body": body, "userId": user_id},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        logging.error("create_post failed: %s", exc)
        return {}


def get_all_users() -> list[dict]:
    try:
        response = session.get(f"{BASE_URL}/users", timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        logging.error("get_all_users failed: %s", exc)
        return []


if __name__ == "__main__":
    # Sprint 4 mapping: get_all_users -> get_all, get_user -> get_one,
    # create_post -> create.
    main()
    failure_drill()

    user = get_user(3)
    logging.info("get_user(3): %s", user["name"] if user else None)

    post = create_post("Hello", "World", 1)
    logging.info("create_post: %s", post)

    users = get_all_users()
    logging.info("get_all_users: %s users", len(users))
