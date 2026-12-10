
CONFIG: dict[str, object] = {
    "host": "localhost",
    "port": 5000,
    "debug": False,
    "max_connections": 100,
    "db_name": "trainee_db",
}


def get_config(key: str, default: object = None) -> object:
    """Safely return a configuration value by key using .get()."""
    return CONFIG.get(key, default)


def update_config(updates: dict[str, object]) -> None:
    """Merge updates into CONFIG using .update() and report changes."""
    for key, new_val in updates.items():
        old_val = CONFIG.get(key, "<unset>")
        print(f"{key}: {old_val} --> {new_val}")
    CONFIG.update(updates)


def reset_config(key: str) -> bool:
    """Remove a key from CONFIG using .pop(); return True if present."""
    missing = object()
    removed = CONFIG.pop(key, missing)
    return removed is not missing


def describe_config() -> list[str]:
    """Return formatted lines describing each key, value, and type."""
    return [
        f"{key} = {value} ({type(value).__name__})"
        for key, value in CONFIG.items()
    ]


# Stretch: register_service using .setdefault()
def register_service(name: str, services: dict[str, list[str]]) -> str:
    """Ensure service exists in services dict with default empty endpoint list."""
    existed = name in services
    services.setdefault(name, [])
    return "exists" if existed else "new"


# Reflection: d['key'] raises KeyError when the key is missing, whereas
# d.get('key', default) safely returns None or a fallback value. In a Flask
# route handling JSON payloads, request.json['user_id'] can crash with a
# KeyError if the client omits 'user_id', whereas request.json.get('user_id')
# lets the endpoint return a proper validation error response instead.


if __name__ == "__main__":
    print(get_config("host"))
    print(get_config("missing"))
    print(get_config("missing", "default"))
    update_config({"debug": True, "port": 8080})
    print(reset_config("debug"))
    print(reset_config("missing_key"))
    for line in describe_config():
        print(line)