from decimal import Decimal


def calculate_batch_fee(
    batch_size: int,
    rate: Decimal,
    discount_pct: Decimal = Decimal("0"),
) -> Decimal:
    """Return the total fee for a batch after an optional discount.

    ``rate`` is the price per unit and ``discount_pct`` is a percentage in
    the inclusive range 0-100.
    """
    if batch_size < 1:
        raise ValueError("batch_size must be at least 1")
    if not Decimal("0") <= discount_pct <= Decimal("100"):
        raise ValueError("discount_pct must be between 0 and 100")

    total = rate * batch_size
    discounted = total * (Decimal("1") - discount_pct / Decimal("100"))

    # Fees are money: keep exactly two decimal places.
    return discounted.quantize(Decimal("0.01"))


def split_fee(total: Decimal, num_parts: int) -> tuple[Decimal, Decimal]:
    """Split ``total`` into equal parts, returning (amount_per_part, remainder)."""
    if num_parts < 1:
        raise ValueError("num_parts must be at least 1")

    amount_per_part = (total // num_parts).quantize(Decimal("0.01"))
    remainder = (total % num_parts).quantize(Decimal("0.01"))
    return amount_per_part, remainder


def format_inr(amount: Decimal) -> str:
    """Format ``amount`` as Indian Rupees with the rupee sign and 2 decimals."""
    quantized = amount.quantize(Decimal("0.01"))
    sign = "-" if quantized < 0 else ""
    whole, fraction = f"{abs(quantized):.2f}".split(".")

    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups: list[str] = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join([*groups, tail])

    return f"{sign}₹{whole}.{fraction}"


def show_division_behaviour() -> None:
    """Print a comparison table of true division (/) and floor division (//)."""
    rows = [
        (7, 2, ""),
        (7, 3, ""),
        (-7, 2, "# floor: rounds towards -infinity, not zero"),
        (-7, 3, "# floor: -3, not -2"),
        (100, 3, ""),
    ]

    print(f"{'expr':<8}{'/':<9}{'//':<6}")
    for left, right, note in rows:
        true_division = left / right
        floor_division = left // right
        expr = f"{left}/{right}"
        print(f"{expr:<8}{round(true_division, 3):<9}{floor_division:<6}{note}")

    # Why each floor result is correct:
    #   7/2   -> 3.5 floors to 3 because 7 = 3*2 + 1.
    #   7/3   -> 2.333... floors to 2 because 7 = 2*3 + 1.
    #  -7/2   -> -3.5 floors to -4 because floor rounds toward negative
    #            infinity, whereas truncating toward zero would give -3.
    #  -7/3   -> -2.333... floors to -3, not -2, for the same reason.
    #  100/3  -> 33.333... floors to 33 because 100 = 33*3 + 1.


def main() -> None:
    print(calculate_batch_fee(10, Decimal("1500"), Decimal("10")))
    print(split_fee(Decimal("13500"), 4))
    print(format_inr(Decimal("13500")))

    print()
    show_division_behaviour()


if __name__ == "__main__":
    main()
