"""Day 11 Assignment 2: Dunder Methods (Money & Wallet)."""

from functools import total_ordering


@total_ordering
class Money:
    def __init__(self, amount: float, currency: str = 'INR') -> None:
        self.amount, self.currency = float(amount), currency

    def __repr__(self) -> str:
        return f'Money({self.amount:g}, {self.currency!r})'

    def __str__(self) -> str:
        sym = '\u20b9' if self.currency == 'INR' else f'{self.currency} '
        return f'{sym}{self.amount:.2f}'

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return (self.amount, self.currency) == (other.amount, other.currency)

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f'Cannot compare {self.currency} and {other.currency}')
        return self.amount < other.amount

    def __add__(self, other: object) -> 'Money':  # Stretch: '+' invokes __add__
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f'Cannot add {self.currency} and {other.currency}')
        return Money(self.amount + other.amount, self.currency)


class Wallet:
    def __init__(self) -> None:
        self._notes: list[Money] = []

    def add(self, m: Money) -> None:
        self._notes.append(m)

    def __len__(self) -> int:
        return len(self._notes)

    def __contains__(self, currency: str) -> bool:
        return any(m.currency == currency for m in self._notes)

    def __call__(self, currency: str) -> float:
        return sum(m.amount for m in self._notes if m.currency == currency)

    def __repr__(self) -> str:
        return f'Wallet({self._notes!r})'


if __name__ == '__main__':
    notes = [Money(250), Money(99.5), Money(1200)]
    print('Sorted:', sorted(notes), '| max:', max(notes), '| str:', str(Money(250)))
    print('Add:', repr(Money(100) + Money(50)))

    w = Wallet()
    for n in notes:
        w.add(n)
    print(f"len(w) -> {len(w)} | 'USD' in w -> {'USD' in w} | w('INR') -> {w('INR')}")

# Reflection: Returning `NotImplemented` tells Python to try the reflected `other.__eq__(self)`
# on the right-hand operand instead of immediately giving up with `False`.
