"""Day 7 Assignment 4: Sets, O(1) Lookup Closures & Permission Operations."""

from collections.abc import Callable

PERMISSIONS: dict[str, set[str]] = {
    'alice': {'read', 'write', 'delete', 'admin'},
    'bob': {'read', 'write'},
    'charlie': {'read'},
    'diana': {'read', 'write', 'delete'},
    'eve': {'read', 'admin'},
}


def unique_cities(trainees: list[dict[str, str]]) -> list[str]:
    """Return sorted unique city names using a set."""
    return sorted({str(t.get('city', '')) for t in trainees if t.get('city')})


def fast_lookup(items: list[str]) -> Callable[[str], bool]:
    """Build a set once and return an O(1) membership-checking closure."""
    seen = set(items)
    return lambda target: target in seen


def safe_discard_all(s: set[str], to_remove: list[str]) -> set[str]:
    """Remove items from s using discard() so missing items do not raise."""
    for item in to_remove:
        s.discard(item)
    return s


def users_with_permission(perm: str, permissions: dict[str, set[str]]) -> set[str]:
    """Return usernames that hold perm."""
    return {u for u, p in permissions.items() if perm in p}


def users_with_all(perms: set[str], permissions: dict[str, set[str]]) -> set[str]:
    """Return usernames holding every permission in perms."""
    return {u for u, p in permissions.items() if perms <= p}


def users_with_any(perms: set[str], permissions: dict[str, set[str]]) -> set[str]:
    """Return usernames holding at least one permission in perms."""
    return {u for u, p in permissions.items() if bool(perms & p)}


def missing_permissions(username: str, required: set[str], permissions: dict[str, set[str]]) -> set[str]:
    """Return missing permissions for username; raise KeyError if unknown."""
    if username not in permissions:
        raise KeyError(username)
    return required - permissions[username]


def can_elevate(username: str, permissions: dict[str, set[str]]) -> bool:
    """Return True when user has 'read' & 'write' but NOT 'admin'."""
    p = permissions.get(username, set())
    return {'read', 'write'} <= p and 'admin' not in p


def resolve_roles(role_perms: dict[str, set[str]], user_roles: dict[str, list[str]]) -> dict[str, set[str]]:
    """Stretch: union effective permissions across each user's assigned roles."""
    return {u: set().union(*(role_perms.get(r, set()) for r in roles)) for u, roles in user_roles.items()}


if __name__ == '__main__':
    print('Cities:', unique_cities([{'city': 'Chennai'}, {'city': 'Mumbai'}, {'city': 'Chennai'}]))
    chk = fast_lookup(['Alice', 'Bob', 'Charlie'])
    print('Lookup:', chk('Alice'), chk('Diana'), '| Discard:', safe_discard_all({'a', 'b', 'c'}, ['b', 'z']))
    print('Admin users:', users_with_permission('admin', PERMISSIONS), '| All r/w/d:', users_with_all({'read', 'write', 'delete'}, PERMISSIONS))
    print('Bob missing:', missing_permissions('bob', {'read', 'write', 'delete', 'admin'}, PERMISSIONS))
    print('Can elevate:', can_elevate('bob', PERMISSIONS), can_elevate('alice', PERMISSIONS), can_elevate('charlie', PERMISSIONS))
    print('Stretch roles:', resolve_roles({'admin': {'read', 'write', 'admin'}, 'editor': {'read', 'write'}, 'viewer': {'read'}}, {'alice': ['admin'], 'bob': ['editor', 'viewer']}))

# Reflection: Sets hash values into buckets for O(1) lookup, unlike list O(n) linear scans;
# the difference becomes clearly noticeable around thousands of items or inside repeated loops.
