import unittest
from bond_price_yield_check import run


class TestTool(unittest.TestCase):
    def test_at_par(self):
        self.assertAlmostEqual(run(dict(face=100,coupon_rate=.05,remaining_payments=10,annual_yield=.05))['calculated_price'],100)
    def test_zero(self):
        self.assertAlmostEqual(run(dict(face=100,coupon_rate=.05,remaining_payments=2,annual_yield=0))['calculated_price'],105)
    def test_inversion(self):
        d=dict(face=100,coupon_rate=.05,remaining_payments=10,annual_yield=.07)
        p=run(d)['calculated_price']; d['observed_price']=p
        self.assertAlmostEqual(run(d)['implied_yield'],.07)
    def test_discount(self):
        self.assertLess(run(dict(face=100,coupon_rate=.02,remaining_payments=10,annual_yield=.07))['calculated_price'],100)
    def test_negative_yield(self):
        d=dict(face=100,coupon_rate=0,remaining_payments=1,payments_per_year=1,observed_price=105)
        self.assertAlmostEqual(run(d)['implied_yield'],100/105-1)
    def test_invalid(self):
        with self.assertRaises(ValueError): run(dict(face=100,coupon_rate=.05,remaining_payments=10,annual_yield=-2))
    def test_zero_price(self):
        with self.assertRaises(ValueError): run(dict(face=100,coupon_rate=0,remaining_payments=1,observed_price=0))


if __name__ == "__main__":
    unittest.main()
