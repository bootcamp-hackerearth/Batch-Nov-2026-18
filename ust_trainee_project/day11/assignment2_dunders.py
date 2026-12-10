from collections import defaultdict
from functools import total_ordering


@total_ordering
class Money:
    """Monetary value with currency and comparison/arithmetic dunders."""

    def __init__(self, amount: float, currency: str = "INR") -> None:
        """Initialise Money with amount and currency code."""
        self.amount = float(amount)
        self.currency = currency

    def __repr__(self) -> str:
        """Return constructor-shaped string representation."""
        return f"Money({self.amount}, {self.currency!r})"

    def __str__(self) -> str:
        """Return human-readable formatted amount."""
        return f"{self.amount:.2f}"

    def __eq__(self, other: object) -> bool:
        """Compare Money instances by value and currency; defer foreign types."""
        if not isinstance(other, Money):
            return NotImplemented
        return (self.amount, self.currency) == (other.amount, other.currency)

    def __lt__(self, other: object) -> bool:
        """Compare two Money objects of matching currency by amount."""
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(
                f"Cannot compare different currencies: {self.currency} vs {other.currency}"
            )
        return self.amount < other.amount

    def __add__(self, other: object) -> "Money":
        """Add two Money objects of the same currency (called by '+' operator)."""
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(
                f"Cannot add different currencies: {self.currency} vs {other.currency}"
            )
        return Money(self.amount + other.amount, self.currency)


class Wallet:
    """Container holding Money items with len, membership, and call support."""

    def __init__(self) -> None:
        """Initialise an empty wallet."""
        self._items: list[Money] = []

    def __repr__(self) -> str:
        """Return constructor-shaped representation."""
        return f"Wallet(items={self._items!r})"

    def add(self, m: Money) -> None:
        """Add a Money instance to the wallet."""
        self._items.append(m)

    def __len__(self) -> int:
        """Return number of Money entries in the wallet."""
        return len(self._items)

    def __contains__(self, currency: object) -> bool:
        """Return True if at least one item matches the given currency."""
        return any(item.currency == currency for item in self._items)

    def __call__(self, currency: str) -> float:
        """Return total amount for the specified currency."""
        totals: defaultdict[str, float] = defaultdict(float)
        for item in self._items:
            totals[item.currency] += item.amount
        return totals[currency]


# Reflection: Returning NotImplemented from __eq__ when given a non-Money
# object tells Python that Money does not know how to compare with that type,
# allowing Python to try other.__eq__(self) or fall back to standard inequality
# rather than forcing False and blocking the other operand's comparison logic.


if __name__ == "__main__":
    notes = [Money(250), Money(99.5), Money(1200)]
    sorted_notes = sorted(notes)
    print("Sorted list (uses __repr__):", sorted_notes)
    print("Smallest:", sorted_notes[0])
    print("Max:", max(notes))
    print("Str sample:", str(Money(250)))
    print("Sum stretch:", Money(100) + Money(50))

    w = Wallet()
    w.add(Money(250, "INR"))
    w.add(Money(99.5, "INR"))
    w.add(Money(1200, "INR"))
    print("len(w):", len(w))
    print("'USD' in w:", "USD" in w)
    print("'INR' in w:", "INR" in w)
    print("w('INR'):", w("INR"))