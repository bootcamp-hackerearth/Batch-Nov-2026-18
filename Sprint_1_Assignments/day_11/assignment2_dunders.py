from functools import total_ordering


@total_ordering
class Money:
    def __init__(self, amount: float, currency: str = "INR") -> None:
        self.amount = amount
        self.currency = currency

    def __repr__(self) -> str:
        return f"Money({self.amount!r}, {self.currency!r})"

    def __str__(self) -> str:
        symbol = {"INR": "₹", "USD": "$", "EUR": "€"}.get(self.currency, "")
        if symbol:
            return f"{symbol}{self.amount:,.2f}"
        return f"{self.amount:,.2f} {self.currency}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError(f"cannot compare {self.currency} with {other.currency}")
        return self.amount < other.amount


class Wallet:
    def __init__(self) -> None:
        self._notes: list[Money] = []

    def add(self, m: Money) -> None:
        self._notes.append(m)

    def __len__(self) -> int:
        return len(self._notes)

    def __contains__(self, currency: str) -> bool:
        return any(note.currency == currency for note in self._notes)

    def __call__(self, currency: str) -> float:
        return float(
            sum(note.amount for note in self._notes if note.currency == currency)
        )


def main() -> None:
    amounts = [Money(250), Money(99.5), Money(1200)]
    print(Money(250))
    print(amounts)
    print(repr(sorted(amounts)[0]))
    print(max(amounts))
    print(f"Money(250) == Money(250, 'USD') -> {Money(250) == Money(250, 'USD')}")

    try:
        Money(10) < Money(10, "USD")
    except ValueError as exc:
        print(f"Money(10) < Money(10, 'USD') -> ValueError: {exc}")

    print()
    w = Wallet()
    for money in (Money(1200), Money(250), Money(99.5)):
        w.add(money)
    print(
        f"len(w) --> {len(w)} | 'INR' in w --> {'INR' in w} | w('INR') --> {w('INR')}"
    )
    print(f"'USD' in w --> {'USD' in w}")


if __name__ == "__main__":
    main()
