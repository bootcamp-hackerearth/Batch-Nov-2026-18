
class InsufficientFundsError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


class BankAccount:
    def __init__(self, balance: float):
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Amount must be positive.")

        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Amount must be positive.")

        if amount > self.balance:
            raise InsufficientFundsError("Insufficient balance.")

        self.balance -= amount

