
class BankAccount:
    def __init__(self, account_holder, balance):
        self.account_holder = account_holder
        self._balance = balance
    @property
    def balance(self):
        return self._balance
    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self._balance += amount
    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self._balance:
            raise ValueError("Insufficient balance")

        self._balance -= amount


account = BankAccount("Giri", 5000)
account.deposit(1000)
account.withdraw(500)
print("Account Holder:", account.account_holder)
print("Available Balance:", account.balance)

# This will raise an AttributeError:
# account.balance = 10000
