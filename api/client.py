import requests

DEFAULT_URL = "https://jsonplaceholder.typicode.com/posts/1"
DEFAULT_TIMEOUT = 5.0


def fetch_public_json(url=DEFAULT_URL, timeout=DEFAULT_TIMEOUT, params=None):
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response.json()


def main():
    data = fetch_public_json()
    print(f"id={data['id']}")
    print(f"title={data['title']}")


if __name__ == "__main__":
    main()
