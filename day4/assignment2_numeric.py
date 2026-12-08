"""Day 4 Assignment 2: Numeric Types & Batch Fee Calculator."""

from decimal import Decimal, localcontext


def calculate_batch_fee(
    batch_size: int, rate: Decimal, discount_pct: Decimal = Decimal('0')
) -> Decimal:
    """Calculate total batch fee after discount using Decimal.

    Args:
        batch_size: Trainee count (>= 1).
        rate: Fee per trainee.
        discount_pct: Optional discount in [0, 100].
    Returns:
        Exact total fee rounded to 2 decimal places.
    Raises:
        ValueError: If batch_size < 1 or discount_pct is outside [0, 100].
    """
    if batch_size < 1 or not Decimal('0') <= discount_pct <= Decimal('100'):
        raise ValueError('Invalid batch_size or discount_pct')
    total = batch_size * rate * (Decimal('1') - discount_pct / Decimal('100'))
    return total.quantize(Decimal('0.01'))


def split_fee(total: Decimal, num_parts: int) -> tuple[Decimal, Decimal]:
    """Split total evenly and return (amount_per_part, remainder).

    Args:
        total: Total Decimal amount.
        num_parts: Number of parts (>= 1).
    Returns:
        Tuple of (per_part, remainder) as Decimals.
    Raises:
        ValueError: If num_parts < 1.
    """
    if num_parts < 1:
        raise ValueError('num_parts must be >= 1')
    per_part = (total // num_parts).quantize(Decimal('0.01'))
    return per_part, (total - per_part * num_parts).quantize(Decimal('0.01'))


def format_inr(amount: Decimal) -> str:
    """Format a Decimal amount as INR with commas and 2 decimals."""
    return f'\u20b9{amount:,.2f}'


def show_division_behaviour() -> None:
    """Print true division (/) vs floor division (//) table."""
    print(f"{'expr':<7} {'/':<7} {'//'}")
    for label, a, b in [('7/2', 7, 2), ('7/3', 7, 3), ('-7/2', -7, 2), ('-7/3', -7, 3), ('100/3', 100, 3)]:
        print(f'{label:<7} {round(a / b, 3):<7} {a // b}')
    # Floor division rounds down towards -infinity (so -7 // 2 is -4, and -7 // 3 is -3).


def demonstrate_precision_stretch() -> None:
    """Stretch: compare Decimal precision 5 vs 50 (default is 28)."""
    with localcontext() as ctx:
        print('Default prec:', ctx.prec)
        ctx.prec = 5
        print('prec=5 :', Decimal('10000') / Decimal('3'))
        ctx.prec = 50
        print('prec=50:', Decimal('10000') / Decimal('3'))


if __name__ == '__main__':
    fee = calculate_batch_fee(10, Decimal('1500'), Decimal('10'))
    print('Fee:', repr(fee), '| Split:', split_fee(fee, 4), '| INR:', format_inr(fee))
    show_division_behaviour()
    demonstrate_precision_stretch()

# Reflection: Floor division rounds towards -infinity so `(a // b) * b + (a % b) == a` stays
# consistent with non-negative remainders for positive divisors (e.g. -7 // 2 is -4 vs -3).
