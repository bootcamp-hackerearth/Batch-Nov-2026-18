from decimal import Decimal


def calculate_batch_fee(
    batch_size: int, rate: Decimal, discount_pct: Decimal = Decimal("0")
) -> Decimal:
    """Calculate total batch fee after applying an optional discount percentage."""
    if batch_size < 1:
        raise ValueError("batch_size must be >= 1")
    if discount_pct < Decimal("0") or discount_pct > Decimal("100"):
        raise ValueError("discount_pct must be between 0 and 100")
    gross = batch_size * rate
    discount = gross * (discount_pct / Decimal("100"))
    return (gross - discount).quantize(Decimal("0.01"))


def split_fee(total: Decimal, num_parts: int) -> tuple[Decimal, Decimal]:
    """Split total Decimal amount into equal parts and return (per_part, remainder)."""
    if num_parts < 1:
        raise ValueError("num_parts must be >= 1")
    per_part = (total // num_parts).quantize(Decimal("0.01"))
    remainder = (total % num_parts).quantize(Decimal("0.01"))
    return per_part, remainder


def format_inr(amount: Decimal) -> str:
    """Format a Decimal amount as Indian Rupees with two decimal places."""
    return f"₹{amount:,.2f}"


def show_division_behaviour() -> None:
    """Print a comparison table of true division (/) vs floor division (//)."""
    pairs = [(7, 2), (7, 3), (-7, 2), (-7, 3), (100, 3)]
    print(f"{'Expr':<8} {'/':<10} {'//':<6}")
    for a, b in pairs:
        # // rounds down towards negative infinity (e.g., -7 // 2 -> -4, -7 // 3 -> -3)
        print(f"{f'{a}/{b}':<8} {a / b:<10.3f} {a // b:<6}")


if __name__ == "__main__":
    print(calculate_batch_fee(10, Decimal("1500"), Decimal("10")))
    print(split_fee(Decimal("13500"), 4))
    print(format_inr(Decimal("13500")))
    show_division_behaviour()