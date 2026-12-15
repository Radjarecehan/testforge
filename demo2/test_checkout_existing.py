"""The repo's existing tests — round numbers, both bugs slip through."""
from checkout import loyalty_points, price_with_tax


def test_tax_round_number():
    assert price_with_tax(100000) == 111000
    assert price_with_tax(0) == 0


def test_points_round_number():
    assert loyalty_points(10000) == 1
    assert loyalty_points(30000) == 3
