import traceback


class BankError(Exception):
    """Base exception for all banking domain failures."""

    # Stretch: structured error dict for API responses
    def to_response(self) -> dict[str, str]:
        return {'error': type(self).__name__, 'message': str(self)}


# Sprint 2 HTTP status mapping for BankError subclasses:
# InvalidAccountError    -> 404 Not Found
# InsufficientFundsError -> 422 Unprocessable Entity
# DailyLimitError        -> 400 Bad Request
# AccountDataError       -> 400 Bad Request


class InsufficientFundsError(BankError):
    """Raised when an account balance cannot cover the requested amount."""

    def __init__(self, balance: float, requested: float) -> None:
        super().__init__(f'insufficient funds: balance {balance:.2f}, requested {requested:.2f}')
        self.balance = balance
        self.requested = requested


class InvalidAccountError(BankError):
    """Raised when a referenced account ID does not exist."""

    def __init__(self, account_id: str) -> None:
        super().__init__(f'unknown account {account_id!r}')
        self.account_id = account_id


class DailyLimitError(BankError):
    """Raised when a transfer exceeds the allowed daily transfer limit."""

    def __init__(self, limit: float) -> None:
        super().__init__(f'transfer exceeds daily limit of {limit:.2f}')
        self.limit = limit


class AccountDataError(BankError):
    """Raised when serialized account lines cannot be parsed."""


def transfer(accounts: dict[str, float], src: str, dst: str, amount: float) -> None:
    """Transfer amount from src to dst after domain validation."""
    daily_limit = 25000.0
    if src not in accounts:
        raise InvalidAccountError(src)
    if dst not in accounts:
        raise InvalidAccountError(dst)
    if amount > daily_limit:
        raise DailyLimitError(daily_limit)
    if amount > accounts[src]:
        raise InsufficientFundsError(accounts[src], amount)

    accounts[src] -= amount
    accounts[dst] += amount


def load_accounts(text: str) -> dict[str, float]:
    """Parse 'id:balance' lines, translating ValueError/IndexError into AccountDataError."""
    accounts: dict[str, float] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            parts = line.split(':')
            acct_id = parts[0].strip()
            balance = float(parts[1].strip())
        except (ValueError, IndexError) as e:
            raise AccountDataError(f'corrupt account line: {line!r}') from e
        accounts[acct_id] = balance
    return accounts


# Recorded chained traceback from load_accounts('A1:bad'):
# ValueError: could not convert string to float: 'bad'
# The above exception was the direct cause of the following exception:
# AccountDataError: corrupt account line: 'A1:bad'


def main() -> None:
    accts = load_accounts('A1:1000\nA2:500')
    print('Loaded accounts ->', accts)

    # Precision catch (InsufficientFundsError) vs family catch (BankError)
    try:
        transfer(accts, 'A1', 'A2', 2000)
    except InsufficientFundsError as e:
        print(f'Precision catch -> balance={e.balance}, requested={e.requested}')

    for bad_call in (
        lambda: transfer(accts, 'A1', 'XX', 500),
        lambda: transfer(accts, 'A1', 'A2', 30000),
    ):
        try:
            bad_call()
        except BankError as e:
            print('Family catch response ->', e.to_response())

    try:
        load_accounts('A1:1000\nBAD_LINE')
    except BankError as e:
        print('\nBoundary translation caught via BankError ->', e)
        print('Chained traceback excerpt:\n' + traceback.format_exc().strip())


if __name__ == '__main__':
    main()

# Reflection:
# One shared base class (`BankError`) lets future modules catch `except BankError:` once
# to handle every error our banking module raises — including new `BankError` subclasses
# added months later — without needing to modify old callers every time a new error is added.
