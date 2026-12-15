"""Tests forged by TestForge for checkout.py — review before commit.

Every test here was executed in an isolated sandbox before being
written. Bug-catching tests fail until the bug is fixed.
"""
import unittest

from checkout import *  # noqa: F401,F403


class TestForgedCheckout(unittest.TestCase):
    def test_loyalty_points__spec_example_2(self):  # 🔴 MENANGKAP BUG — gagal sampai bug diperbaiki
        """menangkap bug: kode bertentangan dengan spec-nya sendiri (skor 110, asal spec-example)."""
        assert loyalty_points(9999) == 0, 'spec says loyalty_points(9999) == 0, got ' + repr(loyalty_points(9999))

    def test_loyalty_points__spec_example_4(self):  # 🔴 MENANGKAP BUG — gagal sampai bug diperbaiki
        """menangkap bug: kode bertentangan dengan spec-nya sendiri (skor 110, asal spec-example)."""
        assert loyalty_points(25999) == 2, 'spec says loyalty_points(25999) == 2, got ' + repr(loyalty_points(25999))

    def test_price_with_tax__spec_example_3(self):  # 🔴 MENANGKAP BUG — gagal sampai bug diperbaiki
        """menangkap bug: kode bertentangan dengan spec-nya sendiri (skor 110, asal spec-example)."""
        assert price_with_tax(550) == 611, 'spec says price_with_tax(550) == 611, got ' + repr(price_with_tax(550))

    def test_price_with_tax__spec_example_4(self):  # 🔴 MENANGKAP BUG — gagal sampai bug diperbaiki
        """menangkap bug: kode bertentangan dengan spec-nya sendiri (skor 110, asal spec-example)."""
        assert price_with_tax(950) == 1055, 'spec says price_with_tax(950) == 1055, got ' + repr(price_with_tax(950))

    def test_loyalty_points__spec_example_3(self):
        """lulus dan mengunci perilaku sesuai spec (skor 60, asal spec-example)."""
        assert loyalty_points(10000) == 1, 'spec says loyalty_points(10000) == 1, got ' + repr(loyalty_points(10000))

    def test_loyalty_points__spec_example_5(self):
        """lulus dan mengunci perilaku sesuai spec (skor 60, asal spec-example)."""
        assert loyalty_points(0) == 0, 'spec says loyalty_points(0) == 0, got ' + repr(loyalty_points(0))

    def test_price_with_tax__spec_example_2(self):
        """lulus dan mengunci perilaku sesuai spec (skor 60, asal spec-example)."""
        assert price_with_tax(100000) == 111000, 'spec says price_with_tax(100000) == 111000, got ' + repr(price_with_tax(100000))

    def test_price_with_tax__spec_example_5(self):
        """lulus dan mengunci perilaku sesuai spec (skor 60, asal spec-example)."""
        assert price_with_tax(0) == 0, 'spec says price_with_tax(0) == 0, got ' + repr(price_with_tax(0))


if __name__ == "__main__":
    unittest.main()
