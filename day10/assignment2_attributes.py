class BankAccount:
    """Bank account with shared class interest rate and account counter."""

    interest_rate: float = 0.03
    total_accounts: int = 0  # Stretch: tracks how many accounts have been created

    def __init__(self, owner: str, balance: float) -> None:
        self.owner = owner
        self.balance = balance
        BankAccount.total_accounts += 1


class BuggyPlaylist:
    """BUGGY pattern: mutable list defined as a class attribute."""

    songs: list[str] = []

    def __init__(self, name: str) -> None:
        self.name = name


class Playlist:
    """FIXED pattern: each instance gets its own songs list inside __init__."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.songs: list[str] = []


def main() -> None:
    # Task 1: Class vs instance attributes & shadowing
    a = BankAccount('Alice', 1000.0)
    b = BankAccount('Bob', 2500.0)

    BankAccount.interest_rate = 0.04
    print('After class update -> a:', a.interest_rate, '| b:', b.interest_rate)

    # Assigning on `a` writes an instance attribute onto `a.__dict__` only
    a.interest_rate = 0.05
    print('After a.interest_rate = 0.05 -> a:', a.interest_rate, '| b:', b.interest_rate)
    print('a.__dict__ ->', a.__dict__)
    # Lookup rule: Python checks `a.__dict__` first (finds 0.05 shadow), while `b` has
    # no `interest_rate` in `b.__dict__` so it falls back to `BankAccount.interest_rate` (0.04).
    print('Total accounts created ->', BankAccount.total_accounts)

    # Task 2: Spring the mutable class-attribute trap, then fix it
    p1 = BuggyPlaylist('Gym')
    p2 = BuggyPlaylist('Study')
    p1.songs.append('Track 1')
    # Captured leak: p2.songs is ['Track 1'] even though we only appended to p1!
    print('Buggy p2.songs after p1 append ->', p2.songs)

    fixed1 = Playlist('Gym')
    fixed2 = Playlist('Study')
    fixed1.songs.append('Track 1')
    print('Fixed fixed1.songs ->', fixed1.songs, '| fixed2.songs ->', fixed2.songs)
    # Connection to Day 8 mutable default argument trap:
    # Both bugs stem from the same rule — expressions evaluated once at definition time
    # (a default `[]` in `def` or a class-body `[]` in `class`) create ONE shared list
    # object reused across calls or instances instead of a fresh list per call/object.


if __name__ == '__main__':
    main()

# Reflection:
# `obj.attr = value` creates or updates an entry directly in `obj.__dict__`, leaving
# the class attribute untouched (shadowing). By contrast, `obj.attr_list.append(x)`
# uses attribute lookup (not assignment) to find the list — if no instance attribute
# exists, it mutates the shared list object stored on the class, affecting every instance.
