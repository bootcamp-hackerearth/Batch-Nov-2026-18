class BankAccount:
    """Bank account demonstrating shared class attributes and instance shadowing."""

    interest_rate: float = 0.03
    total_accounts: int = 0

    def __init__(self, owner: str, balance: float) -> None:
        """Initialise account owner, balance, and increment account counter."""
        self.owner = owner
        self.balance = balance
        BankAccount.total_accounts += 1


class BuggyPlaylist:
    """Buggy playlist sharing a single mutable list across all instances."""

    songs: list[str] = []

    def __init__(self, name: str) -> None:
        """Initialise playlist name."""
        self.name = name


# Captured leak from BuggyPlaylist:
# p1 = BuggyPlaylist('Chill'); p2 = BuggyPlaylist('Workout')
# p1.songs.append('Track 1') -> p2.songs is ['Track 1'] (leaked across instances!)


class Playlist:
    """Fixed playlist creating an independent songs list per instance."""

    def __init__(self, name: str) -> None:
        """Initialise playlist with its own empty list of songs."""
        self.name = name
        self.songs: list[str] = []


# Connection to Day 8's mutable default argument trap:
# Both bugs stem from the same rule: default/class-level mutable objects are
# evaluated and created ONCE at definition time and shared across all calls or
# instances unless initialized fresh inside the function/method body.


# Reflection: Assigning obj.attr = value always creates or updates an entry in
# obj.__dict__ (shadowing the class attribute without changing it), whereas
# obj.attr_list.append(x) looks up the shared list on the class and mutates
# that single list object in place so every instance sees the change.


if __name__ == "__main__":
    acc_a = BankAccount("Alice", 1000.0)
    acc_b = BankAccount("Bob", 2000.0)
    BankAccount.interest_rate = 0.04
    print("Both see 0.04:", acc_a.interest_rate, acc_b.interest_rate)

    # Assigning on acc_a writes to acc_a.__dict__, shadowing the class attribute;
    # lookup checks instance __dict__ first (0.05) before falling back to class (0.04).
    acc_a.interest_rate = 0.05
    print("a.interest_rate:", acc_a.interest_rate, "| b.interest_rate:", acc_b.interest_rate)
    print("acc_a.__dict__:", acc_a.__dict__)
    print("Total accounts:", BankAccount.total_accounts)

    pl1 = Playlist("Chill")
    pl2 = Playlist("Workout")
    pl1.songs.append("Track 1")
    print("pl1.songs:", pl1.songs, "| pl2.songs:", pl2.songs)