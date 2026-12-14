CONFIG: dict[str, object] = {
    "host": "localhost",
    "port": 5000,
    "debug": False,
    "max_connections": 100,
    "db_name": "trainee_db",
}


def get_config(key: str, default: object = None) -> object:
    """Return the value for ``key``, or ``default`` when it is missing."""
    return CONFIG.get(key, default)


def update_config(updates: dict[str, object]) -> None:
    """Merge ``updates`` into CONFIG and print every changed key."""
    old_values = {key: CONFIG.get(key) for key in updates}
    CONFIG.update(updates)

    for key, new_value in updates.items():
        old_value = old_values[key]
        if old_value != new_value:
            print(f"{key}: {old_value} -> {new_value}")


def reset_config(key: str) -> bool:
    """Remove ``key`` from CONFIG, returning True only if it existed."""
    sentinel = object()
    removed = CONFIG.pop(key, sentinel)
    return removed is not sentinel


def describe_config() -> list[str]:
    """Return one ``key = value (type)`` line per configured entry."""
    return [
        f"{key} = {value} ({type(value).__name__})" for key, value in CONFIG.items()
    ]


def main() -> None:
    print(f"get_config('host')               -> {get_config('host')!r}")
    print(f"get_config('missing')            -> {get_config('missing')!r}")
    print(
        f"get_config('missing', 'default') -> " f"{get_config('missing', 'default')!r}"
    )

    print()
    update_config({"debug": True, "port": 8080})

    print()
    print(f"reset_config('debug')       -> {reset_config('debug')}")
    print(f"reset_config('missing_key') -> {reset_config('missing_key')}")

    print()
    print(f"describe_config() -> {describe_config()}")


if __name__ == "__main__":
    main()
