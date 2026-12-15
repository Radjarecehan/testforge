"""Demo target #2: checkout money math with two seeded bugs.

Both bugs are the kind that survive ordinary test suites:

1. ``price_with_tax`` uses Python's banker's rounding (round-half-even)
   instead of the commercial round-half-up the spec promises, so a
   half-rupiah tax amount rounds DOWN on even totals — the shop
   under-collects tax on roughly half of all half-way amounts.
2. ``loyalty_points`` rounds instead of flooring, so a 9,999-rupiah
   order earns a full point it should not.

Existing tests (demo2/test_checkout_existing.py) use round numbers
that never hit either case.
"""


def price_with_tax(price):
    """Return price incl. 11% VAT, rounded half-up to whole rupiah.

    Example: price_with_tax(100000) == 111000
    Example: price_with_tax(550) == 611
    Example: price_with_tax(950) == 1055
    Example: price_with_tax(0) == 0
    """
    # BUG: round() is banker's rounding: round(166.5) == 166, not 167.
    return round(price * 1.11)


def loyalty_points(amount):
    """1 point per full 10,000 rupiah spent; partial blocks earn none.

    Example: loyalty_points(9999) == 0
    Example: loyalty_points(10000) == 1
    Example: loyalty_points(25999) == 2
    Example: loyalty_points(0) == 0
    """
    # BUG: rounds to nearest instead of flooring full blocks.
    return int(amount / 10000 + 0.5)
