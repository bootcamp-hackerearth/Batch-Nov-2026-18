# Section 3.3: free function -- works on a plain amount, no per-object state.
def format_currency(amount: float) -> str:
    """Format a monetary amount in Indian Rupees with two decimal places."""
    return f"₹{amount:,.2f}"


class ShoppingCart:
    """A cart that holds items and can total and describe them."""

    def __init__(self) -> None:
        """Create an empty item list for this cart."""
        self.items: list[tuple[str, float]] = []

    def add(self, name: str, price: float) -> None:
        """Add an item with ``name`` and ``price`` to the cart."""
        self.items.append((name, price))

    def remove(self, name: str) -> bool:
        """Remove the first item named ``name``; return True if removed."""
        for index, (item_name, _) in enumerate(self.items):
            if item_name == name:
                del self.items[index]
                return True
        return False

    def total(self) -> float:
        """Return the sum of all item prices."""
        return sum(price for _, price in self.items)

    def receipt(self) -> str:
        """Describe the cart, using ``total()`` rather than re-summing."""
        count = len(self.items)
        return f"Items: {count} | Total: {format_currency(self.total())}"

    # Section 3.3: method -- needs this cart's own state (self.items) to change its prices.
    def apply_discount(self, percent: float) -> None:
        """Apply a percentage discount to all item prices in place."""
        factor = 1.0 - (percent / 100.0)
        self.items = [(name, price * factor) for name, price in self.items]

    # Section 3.3: method -- needs this cart's own state (self.items) to tell if it is empty.
    def is_empty(self) -> bool:
        """Return True when the cart contains no items."""
        return len(self.items) == 0


def main() -> None:
    cart = ShoppingCart()
    cart.add("Headphones", 650.0)
    cart.add("Keyboard", 500.0)
    cart.add("Mouse", 300.0)

    print(f"after adding three items: {cart.items}")
    print(f"remove('Mouse') -> {cart.remove('Mouse')}")
    print(f"remove('Webcam') -> {cart.remove('Webcam')}")
    print(f"cart.receipt() --> {cart.receipt()!r}")

    print()
    print()
    print(f"cart.is_empty() -> {cart.is_empty()}")
    print(f"format_currency(12500.5) -> {format_currency(12500.5)!r}")

    cart.apply_discount(10.0)
    print("after applying 10% discount:")
    print(f"cart.total() -> {cart.total():.2f}")
    print(f"cart.receipt() --> {cart.receipt()!r}")

    empty_cart = ShoppingCart()
    print(f"empty_cart.is_empty() -> {empty_cart.is_empty()}")


if __name__ == "__main__":
    main()
