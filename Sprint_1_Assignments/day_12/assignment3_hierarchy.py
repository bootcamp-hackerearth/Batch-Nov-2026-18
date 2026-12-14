import traceback


class BankError(Exception):
    """Base class for every bank error."""


class InsufficientFundsError(BankError):
    def __init__(self, balance: float, requested: float) -> None:
        self.balance = balance
        self.requested = requested
        super().__init__(
            f"insufficient funds: balance {balance}, requested {requested}"
        )


class InvalidAccountError(BankError):
    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f"unknown account '{account_id}'")


class DailyLimitError(BankError):
    def __init__(self, limit: float) -> None:
        self.limit = limit
        super().__init__(f"daily limit exceeded: limit {limit}")


class AccountDataError(BankError):
    def __init__(self, line: str) -> None:
        self.line = line
        super().__init__(f"invalid account data: {line!r}")


def transfer(accounts: dict, src: str, dst: str, amount: float) -> None:
    for account_id in (src, dst):
        if account_id not in accounts:
            raise InvalidAccountError(account_id)
    if amount > 25000:
        raise DailyLimitError(25000)
    if accounts[src] < amount:
        raise InsufficientFundsError(accounts[src], amount)
    accounts[src] -= amount
    accounts[dst] += amount


def load_accounts(text: str) -> dict:
    accounts = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            parts = line.split(":")
            account_id = parts[0].strip()
            balance = float(parts[1])
        except (ValueError, IndexError) as e:
            raise AccountDataError(line) from e
        accounts[account_id] = balance
    return accounts


# Chained traceback for load_accounts("A1:1000\nA2:abc"):
# Traceback (most recent call last):
#   File "assignment3_hierarchy.py", line 56, in load_accounts
#     balance = float(parts[1])
# ValueError: could not convert string to float: 'abc'
#
# The above exception was the direct cause of the following exception:
#
# Traceback (most recent call last):
#   File "assignment3_hierarchy.py", line 101, in main
#     load_accounts(corrupt)
#   File "assignment3_hierarchy.py", line 58, in load_accounts
#     raise AccountDataError(line) from e
# AccountDataError: invalid account data: 'A2:abc'


def main() -> None:
    accounts = {"A1": 1000.0, "A2": 500.0}

    try:
        transfer(accounts, "A1", "A2", 1500)
    except InsufficientFundsError as e:
        print(f"InsufficientFundsError: balance={e.balance}, requested={e.requested}")

    for src, dst, amount in (("A1", "XX", 500), ("A1", "A2", 30000)):
        try:
            transfer(accounts, src, dst, amount)
        except BankError as e:
            print(f"{type(e).__name__}: {e}")

    transfer(accounts, "A1", "A2", 100)
    print(accounts)

    print()
    good = "A1:1000\nA2:500"
    corrupt = "A1:1000\nA2:abc"
    print(load_accounts(good))
    try:
        load_accounts(corrupt)
    except BankError as e:
        print(f"{type(e).__name__}: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    main()
