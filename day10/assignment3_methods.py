"""Day 10 Assignment 3: Methods, State Composition & Free Functions."""


def format_currency(amount: float) -> str:
    """Free function: formats a plain amount with no per-object cart state needed."""
    return f'INR {amount:,.2f}'


class ShoppingCart:
    def __init__(self) -> None:
        self.items: list[tuple[str, float]] = []

    def add(self, name: str, price: float) -> None:
        if price <= 0:  # Stretch: invalid price fails fast with ValueError
            raise ValueError(f'price must be > 0, got {price}')
        self.items.append((name, price))

    def remove(self, name: str) -> bool:  # Stretch: absent item returns False cleanly (expected miss)
        for i, (item_name, _) in enumerate(self.items):
            if item_name == name:
                self.items.pop(i)
                return True
        return False

    def total(self) -> float:
        return sum(price for _, price in self.items)

    def receipt(self) -> str:
        return f'Items: {len(self.items)} | Total: {format_currency(self.total())}'

    def apply_discount(self, percent: float) -> None:
        """Method: reads and updates per-object self.items state directly."""
        factor = 1 - percent / 100
        self.items = [(n, round(p * factor, 2)) for n, p in self.items]

    def is_empty(self) -> bool:
        """Method: inspects this cart's own self.items state."""
        return len(self.items) == 0


if __name__ == '__main__':
    cart = ShoppingCart()
    print('Empty?:', cart.is_empty())
    cart.add('Keyboard', 800.0); cart.add('Mouse', 350.0); cart.add('Cable', 150.0)
    print('Removed Cable:', cart.remove('Cable'), '| Missing:', cart.remove('Monitor'))
    print('Receipt:', cart.receipt())
    cart.apply_discount(10)
    print('After 10% off:', cart.receipt())
    try:
        cart.add('Free', 0)
    except ValueError as e:
        print('Validation:', e)

# Reflection: Recomputing `total()` avoids stale cached totals after add/remove/discount, whereas
# caching avoids re-summing huge carts repeatedly between mutations.
