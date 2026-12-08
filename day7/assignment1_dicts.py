"""Day 7 Assignment 1: Dictionary Fundamentals and Safe Access Methods."""

CONFIG: dict[str, object] = {
    'host': 'localhost',
    'port': 5000,
    'debug': False,
    'max_connections': 100,
    'db_name': 'trainee_db',
}

_MISSING = object()


def get_config(key: str, default: object = None) -> object:
    """Return the config value for key using .get(), or default when absent."""
    return CONFIG.get(key, default)


def update_config(updates: dict[str, object]) -> None:
    """Merge updates into CONFIG with .update() and log each changed setting."""
    for key, new_val in updates.items():
        old_val = CONFIG.get(key, '<unset>')
        print(f'  {key}: {old_val!r} --> {new_val!r}')
    CONFIG.update(updates)


def reset_config(key: str) -> bool:
    """Remove key from CONFIG with .pop(); return True if removed, else False."""
    return CONFIG.pop(key, _MISSING) is not _MISSING


def describe_config() -> list[str]:
    """Return formatted 'key = value (type)' lines using .items()."""
    return [f'{k} = {v} ({type(v).__name__})' for k, v in CONFIG.items()]


def register_service(name: str, services: dict[str, list[str]]) -> str:
    """Stretch: register service with an empty endpoint list via .setdefault()."""
    existed = name in services
    services.setdefault(name, [])
    return 'exists' if existed else 'new'


def main() -> None:
    """Run all Day 7 Assignment 1 checks."""
    print("get_config('host') ->", repr(get_config('host')))
    print("get_config('missing') ->", repr(get_config('missing')))
    print("get_config('missing', 'default') ->", repr(get_config('missing', 'default')))

    print('\nupdate_config:')
    update_config({'debug': True, 'port': 8080})

    print("\nreset_config('debug') ->", reset_config('debug'))
    print("reset_config('missing_key') ->", reset_config('missing_key'))

    print('\ndescribe_config:')
    for line in describe_config():
        print(' ', line)

    services: dict[str, list[str]] = {'auth': ['/login']}
    print("\nregister_service('auth') ->", register_service('auth', services))
    print("register_service('billing') ->", register_service('billing', services), services)


if __name__ == '__main__':
    main()

# Reflection:
# `d['key']` raises `KeyError` when `'key'` is missing, whereas `d.get('key')` safely returns
# `None` (or a chosen default). In a Flask route reading optional JSON or query parameters
# like `payload.get('status')`, using `[]` would crash with an unhandled 500 Internal Server
# Error whenever a client omits that optional field.
