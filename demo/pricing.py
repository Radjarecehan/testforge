"""Demo target: pricing helper with a seeded boundary bug.

Spec says orders of 100 or more get 10% off, but the code uses a
strict greater-than, so exactly-100 orders silently miss the discount.
Existing tests (demo/test_pricing_existing.py) never probe the boundary.
"""


def apply_discount(total):
    """Return total after discount. Orders >= 100 get 10% off.

    Example: apply_discount(50) == 50
    Example: apply_discount(100) == 90.0
    Example: apply_discount(200) == 180.0
    """
    if total > 100:  # BUG: spec says >= 100
        return total * 0.9
    return total


def shipping_fee(weight_kg):
    """Free shipping at 5 kg or above, otherwise flat 12.

    Example: shipping_fee(3) == 12
    Example: shipping_fee(5) == 0
    Example: shipping_fee(9) == 0
    """
    if weight_kg >= 5:
        return 0
    return 12
