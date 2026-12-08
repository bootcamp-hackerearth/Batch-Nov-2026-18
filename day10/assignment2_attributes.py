"""Day 10 Assignment 2: Instance vs Class Attributes & Mutable Trap."""


class BankAccount:
    interest_rate: float = 0.03
    total_accounts: int = 0  # Stretch counter

    def __init__(self, owner: str, balance: float) -> None:
        self.owner = owner
        self.balance = balance
        BankAccount.total_accounts += 1


class BuggyPlaylist:
    songs: list[str] = []  # BUG: shared list object across all instances

    def __init__(self, name: str) -> None:
        self.name = name


class Playlist:
    def __init__(self, name: str) -> None:
        self.name = name
        self.songs: list[str] = []  # FIX: fresh list per instance


if __name__ == '__main__':
    a, b = BankAccount('Alice', 1000.0), BankAccount('Bob', 2500.0)
    BankAccount.interest_rate = 0.04
    print('Class update -> a:', a.interest_rate, '| b:', b.interest_rate)

    a.interest_rate = 0.05  # Writes shadow onto a.__dict__; b still reads BankAccount.interest_rate
    print('Shadow -> a:', a.interest_rate, '| b:', b.interest_rate, '| a.__dict__:', a.__dict__)
    print('Total accounts:', BankAccount.total_accounts)

    p1, p2 = BuggyPlaylist('Gym'), BuggyPlaylist('Study')
    p1.songs.append('Track 1')
    print('Buggy leak -> p2.songs:', p2.songs)  # ['Track 1'] leaked across instances!

    f1, f2 = Playlist('Gym'), Playlist('Study')
    f1.songs.append('Track 1')
    print('Fixed -> f1:', f1.songs, '| f2:', f2.songs)
    # Same root cause as Day 8 mutable default trap: expressions evaluated once at definition time
    # create one shared list reused across instances/calls unless initialized fresh inside __init__/body.

# Reflection: `obj.attr = value` writes an entry directly onto `obj.__dict__` (shadowing the
# class), whereas `obj.attr_list.append(x)` looks up and mutates the shared class list in place.
