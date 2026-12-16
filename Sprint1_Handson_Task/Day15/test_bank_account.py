
import pytest

from bank_account import (
    BankAccount,
    InsufficientFundsError,
    InvalidAmountError
)


@pytest.fixture
def account():
    return BankAccount(5000)


def test_deposit(account):
    account.deposit(1000)
    assert account.balance == 6000


def test_withdraw(account):
    account.withdraw(2000)
    assert account.balance == 3000


def test_insufficient_funds(account):
    with pytest.raises(InsufficientFundsError):
        account.withdraw(6000)


def test_invalid_deposit(account):
    with pytest.raises(InvalidAmountError):
        account.deposit(-100)


def test_invalid_withdrawal(account):
    with pytest.raises(InvalidAmountError):
        account.withdraw(0)
