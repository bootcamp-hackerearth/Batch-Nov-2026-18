"""Day 7 Assignment 4: Sets, O(1) Membership Closures, and Set Operations."""

from collections.abc import Callable

PERMISSIONS: dict[str, set[str]] = {
    'alice': {'read', 'write', 'delete', 'admin'},
    'bob': {'read', 'write'},
    'charlie': {'read'},
    'diana': {'read', 'write', 'delete'},
    'eve': {'read', 'admin'},
}


def unique_cities(trainees: list[dict[str, str]]) -> list[str]:
    """Extract sorted unique city names using a set for deduplication."""
    return sorted({str(t.get('city', '')) for t in trainees if t.get('city')})


def fast_lookup(items: list[str]) -> Callable[[str], bool]:
    """Build a set once and return an O(1) membership-checking closure."""
    item_set = set(items)

    def check(target: str) -> bool:
        return target in item_set

    return check


def safe_discard_all(s: set[str], to_remove: list[str]) -> set[str]:
    """Safely discard every item in to_remove from s without raising KeyError."""
    for item in to_remove:
        s.discard(item)
    return s


def users_with_permission(perm: str, permissions: dict[str, set[str]]) -> set[str]:
    """Return usernames holding perm."""
    return {user for user, perms in permissions.items() if perm in perms}


def users_with_all(perms: set[str], permissions: dict[str, set[str]]) -> set[str]:
    """Return usernames holding all requested permissions via issubset/<=."""
    return {user for user, user_perms in permissions.items() if perms <= user_perms}


def users_with_any(perms: set[str], permissions: dict[str, set[str]]) -> set[str]:
    """Return usernames holding at least one requested permission via intersection."""
    return {user for user, user_perms in permissions.items() if bool(perms & user_perms)}


def missing_permissions(
    username: str,
    required: set[str],
    permissions: dict[str, set[str]],
) -> set[str]:
    """Return permissions missing from username; raise KeyError if unknown user."""
    if username not in permissions:
        raise KeyError(username)
    return required - permissions[username]


def can_elevate(username: str, permissions: dict[str, set[str]]) -> bool:
    """Return True if user has 'read' & 'write' but not 'admin' in one expression."""
    user_perms = permissions.get(username, set())
    return {'read', 'write'} <= user_perms and 'admin' not in user_perms


def resolve_role_permissions(
    role_permissions: dict[str, set[str]],
    user_roles: dict[str, list[str]],
) -> dict[str, set[str]]:
    """Stretch: compute effective permissions per user as the union across their roles."""
    effective: dict[str, set[str]] = {}
    for user, roles in user_roles.items():
        merged: set[str] = set()
        for role in roles:
            merged |= role_permissions.get(role, set())
        effective[user] = merged
    return effective


def main() -> None:
    """Run all Day 7 Assignment 4 checks."""
    print(
        'unique_cities ->',
        unique_cities([{'city': 'Chennai'}, {'city': 'Mumbai'}, {'city': 'Chennai'}]),
    )
    checker = fast_lookup(['Alice', 'Bob', 'Charlie'])
    print("fast_lookup('Alice'/'Diana') ->", checker('Alice'), checker('Diana'))
    print("safe_discard_all ->", safe_discard_all({'a', 'b', 'c'}, ['b', 'z']))

    print("users_with_permission('admin') ->", users_with_permission('admin', PERMISSIONS))
    print(
        "users_with_all({'read','write','delete'}) ->",
        users_with_all({'read', 'write', 'delete'}, PERMISSIONS),
    )
    print(
        "users_with_any({'admin','delete'}) ->",
        users_with_any({'admin', 'delete'}, PERMISSIONS),
    )
    print(
        "missing_permissions('bob') ->",
        missing_permissions('bob', {'read', 'write', 'delete', 'admin'}, PERMISSIONS),
    )
    print(
        'can_elevate bob/alice/charlie ->',
        can_elevate('bob', PERMISSIONS),
        can_elevate('alice', PERMISSIONS),
        can_elevate('charlie', PERMISSIONS),
    )

    roles = {
        'admin': {'read', 'write', 'delete', 'admin'},
        'editor': {'read', 'write'},
        'viewer': {'read'},
    }
    print(
        'Stretch effective role permissions ->',
        resolve_role_permissions(roles, {'alice': ['admin'], 'bob': ['editor', 'viewer']}),
    )


if __name__ == '__main__':
    main()

# Reflection:
# `x in set` computes the hash of `x` and jumps directly to its hash-table bucket (`O(1)`
# regardless of size), whereas `x in list` scans elements one by one from index 0 (`O(n)`).
# The speedup becomes clearly noticeable once collections reach thousands of items or when
# membership checks happen repeatedly inside loops over hundreds of records.
