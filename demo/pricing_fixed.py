"""Same module after the one-character fix (> becomes >=)."""


def apply_discount(total):
    """Return total after discount. Orders >= 100 get 10% off.

    Example: apply_discount(50) == 50
    Example: apply_discount(100) == 90.0
    Example: apply_discount(200) == 180.0
    """
    if total >= 100:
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
