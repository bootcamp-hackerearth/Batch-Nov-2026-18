"""Day 4 Assignment 2: Numeric Types and Exact Batch Fee Calculator."""

from decimal import Decimal, localcontext


def calculate_batch_fee(
    batch_size: int,
    rate: Decimal,
    discount_pct: Decimal = Decimal('0'),
) -> Decimal:
    """Calculate total batch fee using exact Decimal arithmetic.

    Args:
        batch_size: Number of trainees (must be >= 1).
        rate: Fee per trainee as a Decimal.
        discount_pct: Optional discount percentage between 0 and 100 inclusive.

    Returns:
        Exact total fee quantized to two decimal places.

    Raises:
        ValueError: If batch_size < 1 or discount_pct is outside [0, 100].
    """
    if batch_size < 1:
        raise ValueError(f'batch_size must be >= 1, got {batch_size}')
    if not Decimal('0') <= discount_pct <= Decimal('100'):
        raise ValueError(f'discount_pct must be 0-100, got {discount_pct}')

    gross = batch_size * rate
    factor = Decimal('1') - (discount_pct / Decimal('100'))
    return (gross * factor).quantize(Decimal('0.01'))


def split_fee(total: Decimal, num_parts: int) -> tuple[Decimal, Decimal]:
    """Split a Decimal total evenly into parts using quotient and remainder.

    Args:
        total: Total Decimal amount to split.
        num_parts: Number of equal parts (must be >= 1).

    Returns:
        Tuple of (amount_per_part, remainder) as Decimals.

    Raises:
        ValueError: If num_parts < 1.
    """
    if num_parts < 1:
        raise ValueError(f'num_parts must be >= 1, got {num_parts}')

    per_part = (total // num_parts).quantize(Decimal('0.01'))
    remainder = (total - per_part * num_parts).quantize(Decimal('0.01'))
    return per_part, remainder


def format_inr(amount: Decimal) -> str:
    """Format a Decimal amount in Indian Rupees with commas and two decimals.

    Args:
        amount: Monetary amount as a Decimal.

    Returns:
        Formatted currency string such as 'Rs.1,500.00' / rupee symbol.
    """
    return f'\u20b9{amount:,.2f}'


def show_division_behaviour() -> None:
    """Print a table comparing true division (/) and floor division (//)."""
    pairs = [
        ('7/2', 7, 2),
        ('7/3', 7, 3),
        ('-7/2', -7, 2),
        ('-7/3', -7, 3),
        ('100/3', 100, 3),
    ]
    print(f"{'expr':<8} {'/':<8} {'//'}")
    for label, a, b in pairs:
        print(f'{label:<8} {round(a / b, 3):<8} {a // b}')
    # Floor division notes:
    #  7 / 2  = 3.5    -> 7 // 2   = 3   (largest integer <= 3.5)
    #  7 / 3  = 2.333  -> 7 // 3   = 2   (largest integer <= 2.333)
    # -7 / 2  = -3.5   -> -7 // 2  = -4  (rounds down towards -infinity, NOT -3)
    # -7 / 3  = -2.333 -> -7 // 3  = -3  (rounds down towards -infinity, NOT -2)
    # 100 / 3 = 33.333 -> 100 // 3 = 33  (largest integer <= 33.333)


def demonstrate_precision_stretch() -> None:
    """Stretch: compare Decimal context precision settings of 5 vs 50."""
    with localcontext() as ctx:
        print('Default Decimal precision:', ctx.prec)  # 28 digits
        ctx.prec = 5
        print('Precision 5 (7 / 3):', Decimal('10000') / Decimal('3'))
        ctx.prec = 50
        print('Precision 50 (7 / 3):', Decimal('10000') / Decimal('3'))


def main() -> None:
    """Run all Day 4 Assignment 2 checks."""
    fee = calculate_batch_fee(10, Decimal('1500'), Decimal('10'))
    print('calculate_batch_fee ->', repr(fee))
    print('split_fee ->', split_fee(fee, 4))
    print('format_inr ->', format_inr(fee))
    print()
    show_division_behaviour()
    print()
    demonstrate_precision_stretch()


if __name__ == '__main__':
    main()

# Reflection:
# Python uses floor division (towards -infinity) so the identity `(a // b) * b + (a % b) == a`
# holds consistently with a non-negative remainder when `b > 0` (useful for wrapping indices
# and clocks). For example, `-7 // 2` is `-4` in Python (floor), whereas truncation towards
# zero gives `-3`.
