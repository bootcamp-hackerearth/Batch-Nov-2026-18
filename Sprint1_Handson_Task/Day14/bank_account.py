
class InsufficientFundsError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


class BankAccount:
    def __init__(self, balance: float):
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive.")

        self.balance += amount
        print("Deposit successful.")

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive.")

        if amount > self.balance:
            raise InsufficientFundsError("Insufficient balance.")

        self.balance -= amount
        print("Withdrawal successful.")

    def display_balance(self) -> None:
        print("Current balance:", self.balance)


account = BankAccount(5000)

try:
    account.deposit(1000)
    account.withdraw(2000)
    account.display_balance()

except InvalidAmountError as error:
    print("Invalid amount:", error)

except InsufficientFundsError as error:
    print("Transaction failed:", error)
