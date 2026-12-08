from functools import total_ordering


@total_ordering
class Money:
    """Currency-aware monetary value with native dunder comparisons."""

    def __init__(self, amount: float, currency: str = 'INR') -> None:
        self.amount = float(amount)
        self.currency = currency

    def __repr__(self) -> str:
        return f'Money({self.amount:g}, {self.currency!r})'

    def __str__(self) -> str:
        prefix = 'Rs.' if self.currency == 'INR' else f'{self.currency} '
        return f'{prefix}{self.amount:.2f}'

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return (self.amount, self.currency) == (other.amount, other.currency)

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f'cannot compare {self.currency} with {other.currency}')
        return self.amount < other.amount

    # Stretch: '+' calls __add__
    def __add__(self, other: object) -> 'Money':
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f'cannot add {self.currency} and {other.currency}')
        return Money(self.amount + other.amount, self.currency)


class Wallet:
    """Container holding Money notes with len(), in, and callable total lookup."""

    def __init__(self) -> None:
        self._notes: list[Money] = []

    def add(self, money: Money) -> None:
        self._notes.append(money)

    def __len__(self) -> int:
        return len(self._notes)

    def __contains__(self, currency: str) -> bool:
        return any(note.currency == currency for note in self._notes)

    def __call__(self, currency: str) -> float:
        return sum(note.amount for note in self._notes if note.currency == currency)

    def __repr__(self) -> str:
        return f'Wallet(notes={self._notes!r})'


def main() -> None:
    notes = [Money(250), Money(99.5), Money(1200)]
    print('Sorted Money (uses __repr__) ->', sorted(notes))
    print('Max Money (uses __str__) ->', max(notes))
    print('Equal check ->', Money(250) == Money(250.0, 'INR'), Money(250) == '250')

    # Stretch: '+' triggers Money.__add__
    combined = Money(100) + Money(50)
    print('Money(100) + Money(50) ->', repr(combined))

    w = Wallet()
    for note in notes:
        w.add(note)
    print(f"len(w) -> {len(w)} | 'INR' in w -> {'INR' in w} | 'USD' in w -> {'USD' in w} | w('INR') -> {w('INR')}")


if __name__ == '__main__':
    main()

# Reflection:
# Returning `NotImplemented` (instead of `False`) tells Python "I do not know how to
# compare against this foreign type." Python then tries the reflected comparison on
# the other object (`other.__eq__(self)`) before falling back to `False` if neither knows.
