"""The repo's existing tests — they all pass and miss the bug."""
from pricing import apply_discount, shipping_fee


def test_small_order_no_discount():
    assert apply_discount(50) == 50


def test_big_order_discount():
    assert apply_discount(200) == 180.0


def test_shipping():
    assert shipping_fee(3) == 12
    assert shipping_fee(9) == 0
