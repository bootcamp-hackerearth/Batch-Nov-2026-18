
class BankAccount:
    def __init__(self, account_holder, balance=0):
        self.account_holder = account_holder
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")

        self.balance += amount

        self.history.append(f"Deposited: {amount}")

        print("Deposit successful")

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")

        if amount > self.balance:
            raise ValueError("Insufficient funds")

        self.balance -= amount

        self.history.append(f"Withdrawn: {amount}")

        print("Withdrawal successful")

    def display_balance(self):
        print("Account Holder:", self.account_holder)
        print("Balance:", self.balance)

    def show_history(self):
        print("Transaction History:")

        for transaction in self.history:
            print(transaction)


# Creating an account
account = BankAccount("Giri", 5000)

account.deposit(2000)
account.withdraw(1000)

account.display_balance()
account.show_history()


