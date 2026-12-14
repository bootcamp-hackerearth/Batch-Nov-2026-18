
class Money:
    def __init__(self, amount, currency):
        self.amount = amount
        self.currency = currency

    def __str__(self):
        return f"{self.currency} {self.amount:.2f}"

    def __repr__(self):
        return f"Money({self.amount}, '{self.currency}')"

    
    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented

        return (
            self.amount == other.amount
            and self.currency == other.currency
        )

    def __lt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented

        if self.currency != other.currency:
            raise ValueError("Cannot compare different currencies")

        return self.amount < other.amount



money1 = Money(1500, "INR")

print("User Display:")
print(money1)

print("\nDeveloper Display:")
print(repr(money1))


