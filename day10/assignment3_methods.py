def format_currency(amount: float) -> str:
    """Format a plain monetary amount with thousands separators."""
    return f'INR {amount:,.2f}'


# Placement justification (format_currency): free function — it operates on a plain
# float and needs no per-object ShoppingCart state.


class ShoppingCart:
    """Shopping cart holding (item_name, price) entries."""

    def __init__(self) -> None:
        self.items: list[tuple[str, float]] = []

    def add(self, name: str, price: float) -> None:
        """Add an item after validating that price is positive."""
        # Stretch: reject invalid inputs fast with ValueError
        if price <= 0:
            raise ValueError(f'price must be positive, got {price}')
        self.items.append((name, price))

    def remove(self, name: str) -> bool:
        """Remove the first matching item by name; return False if absent."""
        # Stretch: missing item during removal is a normal False outcome, not a crash
        for idx, (item_name, _) in enumerate(self.items):
            if item_name == name:
                self.items.pop(idx)
                return True
        return False

    def total(self) -> float:
        """Return the current sum of all item prices."""
        return sum(price for _, price in self.items)

    def receipt(self) -> str:
        """Build a receipt summary by calling self.total()."""
        return f'Items: {len(self.items)} | Total: {format_currency(self.total())}'

    def apply_discount(self, percent: float) -> None:
        """Reduce every item price in this cart by `percent`."""
        if not 0 <= percent <= 100:
            raise ValueError(f'percent must be 0-100, got {percent}')
        factor = 1 - (percent / 100)
        self.items = [(name, round(price * factor, 2)) for name, price in self.items]

    # Placement justification (apply_discount): method on ShoppingCart — it reads and
    # updates `self.items` directly.

    def is_empty(self) -> bool:
        """Return True when the cart contains no items."""
        return len(self.items) == 0

    # Placement justification (is_empty): method on ShoppingCart — it inspects the
    # cart's own `self.items` state.


# Error-strategy note (Stretch):
# A non-positive price in `add()` is invalid input that violates business invariants, so
# it fails fast with ValueError. Trying to remove an absent item is an expected lookup
# miss, so returning False lets callers check `if not cart.remove(...):` cleanly.


def main() -> None:
    cart = ShoppingCart()
    print('Empty initially? ->', cart.is_empty())

    cart.add('Keyboard', 800.0)
    cart.add('Mouse', 350.0)
    cart.add('Cable', 150.0)

    removed = cart.remove('Cable')
    print('Removed Cable ->', removed, '| Missing item ->', cart.remove('Monitor'))
    print('Receipt ->', cart.receipt())

    cart.apply_discount(10)
    print('After 10% discount ->', cart.receipt())

    try:
        cart.add('Freebie', 0)
    except ValueError as exc:
        print('Invalid price error ->', exc)


if __name__ == '__main__':
    main()

# Reflection:
# 1. Recomputing `total()` on each call guarantees the value can never go stale or fall
#    out of sync after `add()`, `remove()`, or `apply_discount()` edits `self.items`.
# 2. Caching the total in an attribute avoids re-looping over a huge cart when `total()`
#    is read repeatedly between edits.
