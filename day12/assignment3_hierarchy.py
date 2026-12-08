"""Day 12 Assignment 3: Custom Exception Hierarchy (BankError)."""


class BankError(Exception):
    """Base exception for all banking domain errors."""

    def to_response(self) -> dict[str, str]:  # Stretch: structured error payload
        return {'error': type(self).__name__, 'message': str(self)}


# Sprint 2 HTTP map: InvalidAccountError->404, InsufficientFundsError->422, DailyLimitError/AccountDataError->400


class InsufficientFundsError(BankError):
    """Raised when balance cannot cover requested transfer."""

    def __init__(self, balance: float, requested: float) -> None:
        super().__init__(f'insufficient funds: balance {balance:.2f}, requested {requested:.2f}')
        self.balance, self.requested = balance, requested


class InvalidAccountError(BankError):
    """Raised when an account ID does not exist."""

    def __init__(self, account_id: str) -> None:
        super().__init__(f'unknown account {account_id!r}')
        self.account_id = account_id


class DailyLimitError(BankError):
    """Raised when transfer exceeds daily limit."""

    def __init__(self, limit: float) -> None:
        super().__init__(f'transfer exceeds daily limit of {limit:.2f}')
        self.limit = limit


class AccountDataError(BankError):
    """Raised when account lines fail to parse."""


def transfer(accounts: dict[str, float], src: str, dst: str, amount: float) -> None:
    if src not in accounts:
        raise InvalidAccountError(src)
    if dst not in accounts:
        raise InvalidAccountError(dst)
    if amount > 25000.0:
        raise DailyLimitError(25000.0)
    if amount > accounts[src]:
        raise InsufficientFundsError(accounts[src], amount)
    accounts[src] -= amount
    accounts[dst] += amount


def load_accounts(text: str) -> dict[str, float]:
    accounts: dict[str, float] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            acct_id, bal = line.split(':')
            accounts[acct_id.strip()] = float(bal.strip())
        except (ValueError, IndexError) as e:
            # Chained traceback links ValueError/IndexError -> AccountDataError:
            raise AccountDataError(f'corrupt account line: {line!r}') from e
    return accounts


if __name__ == '__main__':
    accts = load_accounts('A1:1000\nA2:500')
    try:
        transfer(accts, 'A1', 'A2', 2000)
    except InsufficientFundsError as e:
        print(f'Precision -> balance={e.balance}, requested={e.requested}')

    for bad in (lambda: transfer(accts, 'A1', 'XX', 500), lambda: transfer(accts, 'A1', 'A2', 30000), lambda: load_accounts('BAD')):
        try:
            bad()
        except BankError as e:
            print('Family catch:', e.to_response())

# Reflection: A shared `BankError` base lets future callers write `except BankError:` once to catch
# every failure in the module — including new subclasses added months later.
