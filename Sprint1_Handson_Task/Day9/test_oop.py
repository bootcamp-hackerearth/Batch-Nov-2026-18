
from book_class import Book
from bank_account import BankAccount


# Testing Book class
book = Book("Python", "John", 2022)

assert book.title == "Python"
assert book.author == "John"
assert book.year == 2022

assert Book.is_valid_year(2025) is True
assert Book.is_valid_year(2030) is False


# Testing class method
book2 = Book.from_string("Java,David,2020")

assert book2.title == "Java"
assert book2.author == "David"


# Testing BankAccount class
account = BankAccount("Giri", 5000)

account.deposit(1000)

assert account.balance == 6000

account.withdraw(2000)

assert account.balance == 4000


# Testing insufficient funds
try:
    account.withdraw(10000)
except ValueError:
    print("Insufficient funds test passed")
else:
    assert False, "Expected ValueError"


print("All tests passed successfully!")
