from collections.abc import Callable

PERMISSIONS: dict[str, set[str]] = {
    "alice": {"read", "write", "delete", "admin"},
    "bob": {"read", "write"},
    "charlie": {"read"},
    "diana": {"read", "write", "delete"},
    "eve": {"read", "admin"},
}


def unique_cities(trainees: list[dict]) -> list[str]:
    """Return the distinct city values, sorted alphabetically."""
    return sorted({trainee["city"] for trainee in trainees})


def fast_lookup(items: list[str]) -> Callable[[str], bool]:
    """Build a set once, then return an O(1) membership-checking closure."""
    lookup = set(items)

    def contains(item: str) -> bool:
        """Return True when ``item`` is in the captured set."""
        return item in lookup

    return contains


def safe_discard_all(s: set, to_remove: list) -> set:
    """Discard every item in ``to_remove`` from ``s`` and return ``s``."""
    for item in to_remove:
        s.discard(item)
    return s


def users_with_permission(perm: str, permissions: dict) -> set[str]:
    """Return the users who hold ``perm``."""
    return {user for user, user_perms in permissions.items() if perm in user_perms}


def users_with_all(perms: set[str], permissions: dict) -> set[str]:
    """Return the users who hold every permission in ``perms``."""
    return {user for user, user_perms in permissions.items() if perms <= user_perms}


def users_with_any(perms: set[str], permissions: dict) -> set[str]:
    """Return the users who hold at least one permission in ``perms``."""
    return {user for user, user_perms in permissions.items() if perms & user_perms}


def missing_permissions(
    username: str, required: set[str], permissions: dict
) -> set[str]:
    """Return the permissions in ``required`` that ``username`` lacks.

    Raises:
        KeyError: If ``username`` is not in ``permissions``.
    """
    if username not in permissions:
        raise KeyError(username)
    return required - permissions[username]


def can_elevate(username: str, permissions: dict) -> bool:
    """True when the user has read and write but not admin."""
    return {"read", "write"} <= permissions[username] and "admin" not in permissions[
        username
    ]


def main() -> None:
    trainees = [{"city": "Chennai"}, {"city": "Mumbai"}, {"city": "Chennai"}]
    print(f"unique_cities({trainees!r})")
    print(f"--> {unique_cities(trainees)}")

    print()
    checker = fast_lookup(["Alice", "Bob", "Charlie"])
    print(f"checker('Alice')   -> {checker('Alice')}")
    print(f"checker('Diana')   -> {checker('Diana')}")

    print()
    permissions = {"read", "write", "delete"}
    print(
        f"safe_discard_all({permissions}, ['write', 'admin'])"
        f" -> {safe_discard_all(permissions, ['write', 'admin'])}"
    )

    print()
    print(
        "users_with_permission('admin', PERMISSIONS) -> "
        f"{users_with_permission('admin', PERMISSIONS)}"
    )
    print(
        "users_with_all({'read', 'write', 'delete'}, PERMISSIONS) -> "
        f"{users_with_all({'read', 'write', 'delete'}, PERMISSIONS)}"
    )
    print(
        "users_with_any({'admin', 'delete'}, PERMISSIONS) -> "
        f"{users_with_any({'admin', 'delete'}, PERMISSIONS)}"
    )
    print(
        "missing_permissions('bob', {'read', 'write', 'delete', 'admin'}) -> "
        f"{missing_permissions('bob', {'read', 'write', 'delete', 'admin'}, PERMISSIONS)}"
    )

    print()
    for username in ("bob", "alice", "charlie"):
        print(
            f"can_elevate('{username}', PERMISSIONS) -> {can_elevate(username, PERMISSIONS)}"
        )

    try:
        missing_permissions("nobody", {"read"}, PERMISSIONS)
    except KeyError as exc:
        print(f"missing_permissions('nobody', ...) -> KeyError: {exc}")


if __name__ == "__main__":
    main()
