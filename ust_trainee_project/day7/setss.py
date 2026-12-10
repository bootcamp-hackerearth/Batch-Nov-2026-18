
from typing import Any, Callable

PERMISSIONS: dict[str, set[str]] = {
    "alice": {"read", "write", "delete", "admin"},
    "bob": {"read", "write"},
    "charlie": {"read"},
    "diana": {"read", "write", "delete"},
    "eve": {"read", "admin"},
}


def unique_cities(trainees: list[dict[str, Any]]) -> list[str]:
    """Return sorted list of unique city names from trainee records."""
    cities = {
        str(record["city"])
        for record in trainees
        if record.get("city") is not None
    }
    return sorted(cities)


def fast_lookup(items: list[str]) -> Callable[[str], bool]:
    """Build a set once and return a closure for O(1) membership checks."""
    lookup_set = set(items)

    def contains(target: str) -> bool:
        return target in lookup_set

    return contains


def safe_discard_all(s: set[Any], to_remove: list[Any]) -> set[Any]:
    """Remove elements in to_remove from s using .discard() without errors."""
    for item in to_remove:
        s.discard(item)
    return s


def users_with_permission(
    perm: str, permissions: dict[str, set[str]] = PERMISSIONS
) -> set[str]:
    """Return usernames that hold the specified permission."""
    return {user for user, perms in permissions.items() if perm in perms}


def users_with_all(
    perms: set[str], permissions: dict[str, set[str]] = PERMISSIONS
) -> set[str]:
    """Return usernames that have all required permissions."""
    return {user for user, user_perms in permissions.items() if perms <= user_perms}


def users_with_any(
    perms: set[str], permissions: dict[str, set[str]] = PERMISSIONS
) -> set[str]:
    """Return usernames that have at least one of the given permissions."""
    return {
        user for user, user_perms in permissions.items() if bool(user_perms & perms)
    }


def missing_permissions(
    username: str,
    required: set[str],
    permissions: dict[str, set[str]] = PERMISSIONS,
) -> set[str]:
    """Return permissions in required that username lacks; raise KeyError if missing."""
    user_perms = permissions[username]
    return required - user_perms


def can_elevate(
    username: str, permissions: dict[str, set[str]] = PERMISSIONS
) -> bool:
    """Return True if user has 'read' and 'write' but not 'admin'."""
    user_perms = permissions.get(username, set())
    return ({"read", "write"} <= user_perms) and not ({"admin"} & user_perms)


# Stretch: Role-based effective permissions via union
def effective_permissions(
    role_permissions: dict[str, set[str]], user_roles: dict[str, list[str]]
) -> dict[str, set[str]]:
    """Compute effective permission set per user as union of assigned roles."""
    result: dict[str, set[str]] = {}
    for user, roles in user_roles.items():
        combined: set[str] = set()
        for role in roles:
            combined |= role_permissions.get(role, set())
        result[user] = combined
    return result


# Reflection: A list membership check ('x in lst') is O(n) and starts feeling
# slow once collections reach hundreds or thousands of items or run inside nested
# loops. A set achieves O(1) average lookup because elements are hashed into
# hash-table buckets directly rather than scanned sequentially.


if __name__ == "__main__":
    print("unique_cities:", unique_cities([{"city": "Chennai"}, {"city": "Mumbai"}, {"city": "Chennai"}]))
    checker = fast_lookup(["Alice", "Bob", "Charlie"])
    print("checker Alice:", checker("Alice"), "Diana:", checker("Diana"))
    print("admin users:", users_with_permission("admin"))
    print("all r/w/d:", users_with_all({"read", "write", "delete"}))
    print("missing bob:", missing_permissions("bob", {"read", "write", "delete", "admin"}))
    print("can_elevate bob:", can_elevate("bob"), "alice:", can_elevate("alice"), "charlie:", can_elevate("charlie"))