
def format_currency(amount: float) -> str:
    """Format a numeric amount with commas and two decimal places."""
    # Free function: operates on a plain scalar float with no per-object state.
    return f"{amount:,.2f}"


def is_empty(cart: "ShoppingCart") -> bool:
    """Return True if the given shopping cart has no items."""
    # Free function: inspects public cart state without needing internal mutation.
    return len(cart.items) == 0


class ShoppingCart:
    """Shopping cart managing line items and computing totals."""

    def __init__(self) -> None:
        """Initialise an empty shopping cart."""
        self.items: list[tuple[str, float]] = []

    def add(self, name: str, price: float) -> None:
        """Add an item with a positive price to the cart."""
        # Stretch: reject invalid non-positive prices immediately via ValueError.
        if price <= 0:
            raise ValueError(f"price must be positive, got {price}")
        self.items.append((name, price))

    def remove(self, name: str) -> bool:
        """Remove first matching item by name; return True if removed else False."""
        # Stretch: missing item on remove is a normal lookup miss, so return False.
        for idx, (item_name, _) in enumerate(self.items):
            if item_name == name:
                self.items.pop(idx)
                return True
        return False

    def total(self) -> float:
        """Return sum of all item prices in the cart."""
        return sum(price for _, price in self.items)

    def apply_discount(self, percent: float) -> None:
        """Reduce every item's price in place by percent."""
        # Method on ShoppingCart: mutates this specific cart's internal items state.
        if not 0 <= percent <= 100:
            raise ValueError("percent must be between 0 and 100")
        factor = 1.0 - (percent / 100.0)
        self.items = [(name, round(price * factor, 2)) for name, price in self.items]

    def receipt(self) -> str:
        """Return summary receipt composing through self.total()."""
        return f"Items: {len(self.items)} | Total: {format_currency(self.total())}"


# Reflection: Recomputing total() on each call avoids stale-cache bugs when
# items are modified, whereas caching a running total in an attribute makes
# repeated total() reads O(1) without scanning all items.


if __name__ == "__main__":
    cart = ShoppingCart()
    cart.add("Keyboard", 750.0)
    cart.add("Mouse", 400.0)
    cart.add("Cable", 150.0)
    cart.remove("Cable")
    print(cart.receipt())
    print("is_empty:", is_empty(cart))