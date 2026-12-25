from decimal import Decimal
import unittest
from estimate import estimate


class PricingTests(unittest.TestCase):
    def test_discount_and_threshold(self):
        model = {"input": 10, "output": 50, "discountPercent": 10,
                 "highContextPrices": {"threshold": 20000, "input": 20, "output": 75}}
        self.assertEqual(estimate(model, 19999, 2000), Decimal('0.269991'))
        self.assertEqual(estimate(model, 20000, 2000), Decimal('0.495'))

    def test_no_threshold(self):
        model = {"input": Decimal('0.18'), "output": Decimal('0.88')}
        self.assertEqual(estimate(model, 20000, 2000), Decimal('0.00536'))
