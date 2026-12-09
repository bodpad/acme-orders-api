import unittest

from orders import money


class MoneyTest(unittest.TestCase):
    def test_subtotal_multiplies_quantities(self):
        items = [{"sku": "WIDGET-S", "quantity": 2}, {"sku": "CABLE-USB", "quantity": 1}]
        self.assertEqual(money.subtotal_cents(items), 2 * 1299 + 899)

    def test_ten_percent_of_round_amount(self):
        self.assertEqual(money.discount_cents(10000, 10), 1000)

    def test_discount_rounds_to_nearest_cent(self):
        self.assertEqual(money.discount_cents(5997, 10), 600)
        self.assertEqual(money.discount_cents(5994, 10), 599)

    def test_discount_rounds_half_up(self):
        self.assertEqual(money.discount_cents(5995, 10), 600)

    def test_no_coupon_no_discount(self):
        self.assertEqual(money.discount_cents(4321, 0), 0)

    def test_shipping_charged_below_threshold(self):
        self.assertEqual(money.shipping_cents(4999), 599)

    def test_free_shipping_at_threshold(self):
        self.assertEqual(money.shipping_cents(5000), 0)

    def test_format(self):
        self.assertEqual(money.format_cents(1999), "$19.99")


if __name__ == "__main__":
    unittest.main()
