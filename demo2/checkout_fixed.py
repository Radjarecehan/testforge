"""Same module after both fixes (round-half-up + floor)."""
from decimal import ROUND_HALF_UP, Decimal


def price_with_tax(price):
    """Return price incl. 11% VAT, rounded half-up to whole rupiah.

    Example: price_with_tax(100000) == 111000
    Example: price_with_tax(550) == 611
    Example: price_with_tax(950) == 1055
    Example: price_with_tax(0) == 0
    """
    return int(
        (Decimal(price) * Decimal("1.11")).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
    )


def loyalty_points(amount):
    """1 point per full 10,000 rupiah spent; partial blocks earn none.

    Example: loyalty_points(9999) == 0
    Example: loyalty_points(10000) == 1
    Example: loyalty_points(25999) == 2
    Example: loyalty_points(0) == 0
    """
    return amount // 10000
