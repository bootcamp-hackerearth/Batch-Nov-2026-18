class BankAccount:
    """Bank account with a shared class-level interest rate."""

    interest_rate = 0.03

    def __init__(self, owner: str, balance: float) -> None:
        """Store the owner name and opening balance."""
        self.owner = owner
        self.balance = balance


class BuggyPlaylist:
    """BUGGY: the song list lives on the class, so all playlists share it."""

    songs: list[str] = []

    def __init__(self, name: str) -> None:
        """Store the playlist name only."""
        self.name = name

    def add(self, song: str) -> None:
        """Append ``song`` to the shared class list."""
        self.songs.append(song)


class Playlist:
    """FIXED: every instance gets its own list in ``__init__``."""

    def __init__(self, name: str) -> None:
        """Store the name and create a fresh, per-instance song list."""
        self.name = name
        self.songs: list[str] = []

    def add(self, song: str) -> None:
        """Append ``song`` to this playlist's own list."""
        self.songs.append(song)


def main() -> None:
    a = BankAccount("Alice", 1000.0)
    b = BankAccount("Bob", 500.0)

    print(f"BankAccount.interest_rate -> {BankAccount.interest_rate}")
    print(f"a.interest_rate -> {a.interest_rate}")
    print(f"b.interest_rate -> {b.interest_rate}")

    print()
    BankAccount.interest_rate = 0.04
    print("after BankAccount.interest_rate = 0.04:")
    print(f"a.interest_rate -> {a.interest_rate}")
    print(f"b.interest_rate -> {b.interest_rate}")
    # Both accounts see 0.04: neither has its own interest_rate, so both
    # lookups fall through to the class attribute.

    print()
    a.interest_rate = 0.05
    print(f"a.interest_rate --> {a.interest_rate}  (instance shadow)")
    print(f"b.interest_rate --> {b.interest_rate}  (class value)")
    print(f"a.__dict__ -> {a.__dict__}")
    # Lookup checks the instance __dict__ first, then the class. Assigning
    # a.interest_rate puts a new entry in a.__dict__, which shadows the class
    # value for a only; b still finds 0.04 on BankAccount.

    print()
    road_trip = BuggyPlaylist("Road Trip")
    chill = BuggyPlaylist("Chill")
    road_trip.add("Highway Star")
    print(f"road_trip.songs -> {road_trip.songs}")
    print(f"chill.songs     -> {chill.songs}")
    # Captured leak: chill.songs also shows ['Highway Star'] even though only
    # road_trip.add() was called. Both instances resolve songs to the single
    # list created once in the class body.

    print()
    first = Playlist("Road Trip")
    second = Playlist("Chill")
    first.add("Highway Star")
    print(f"first.songs  -> {first.songs}")
    print(f"second.songs -> {second.songs}")
    print(f"same list?   -> {first.songs is second.songs}")
    # Fixed: each __init__ call builds a new list, so second stays empty.

    # The single rule behind both traps: a mutable object created in a class
    # body (like a default argument) is built ONCE, at definition time, and
    # every instance or call reuses that same object. Mutating it through one
    # path is visible through all the others, so the fix is to create the
    # mutable value per instance (or per call) instead of once at definition.


if __name__ == "__main__":
    main()
