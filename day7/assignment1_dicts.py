"""Day 7 Assignment 1: Dictionary Fundamentals & Safe Access."""

CONFIG: dict[str, object] = {
    'host': 'localhost', 'port': 5000, 'debug': False, 'max_connections': 100, 'db_name': 'trainee_db'
}
_MISSING = object()


def get_config(key: str, default: object = None) -> object:
    """Return CONFIG value for key via .get(), or default if missing."""
    return CONFIG.get(key, default)


def update_config(updates: dict[str, object]) -> None:
    """Merge updates into CONFIG with .update() and print each changed key."""
    for k, v in updates.items():
        print(f'  {k}: {CONFIG.get(k)!r} --> {v!r}')
    CONFIG.update(updates)


def reset_config(key: str) -> bool:
    """Remove key from CONFIG with .pop(); return True if removed."""
    return CONFIG.pop(key, _MISSING) is not _MISSING


def describe_config() -> list[str]:
    """Return 'key = value (type)' strings using .items()."""
    return [f'{k} = {v} ({type(v).__name__})' for k, v in CONFIG.items()]


def register_service(name: str, services: dict[str, list[str]]) -> str:
    """Stretch: add service with default [] via .setdefault() and return 'new'/'exists'."""
    status = 'exists' if name in services else 'new'
    services.setdefault(name, [])
    return status


if __name__ == '__main__':
    print(get_config('host'), '|', get_config('missing'), '|', get_config('missing', 'default'))
    update_config({'debug': True, 'port': 8080})
    print('reset debug:', reset_config('debug'), '| reset missing:', reset_config('missing_key'))
    print('Config:', describe_config())
    svcs: dict[str, list[str]] = {'auth': ['/login']}
    print('Services:', register_service('auth', svcs), register_service('billing', svcs), svcs)

# Reflection: `d['key']` raises KeyError when absent while `d.get('key')` returns a default;
# in Flask routes reading optional JSON fields, `[]` causes a 500 error when omitted.
