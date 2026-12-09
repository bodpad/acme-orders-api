import unittest

from orders.store import OrderStore, ValidationError


def store_with(n):
    store = OrderStore()
    for i in range(n):
        store.create(f"customer-{i}", [{"sku": "WIDGET-M", "quantity": 1}])
    return store


class StoreTest(unittest.TestCase):
    def test_create_computes_total(self):
        order = OrderStore().create("ann", [{"sku": "WIDGET-L", "quantity": 2}])
        self.assertEqual(order["subtotal"], 5998)
        self.assertEqual(order["shipping"], 0)
        self.assertEqual(order["total"], 5998)

    def test_small_order_pays_shipping(self):
        order = OrderStore().create("ann", [{"sku": "WIDGET-S", "quantity": 1}])
        self.assertEqual(order["total"], 1299 + 599)

    def test_shipping_uses_subtotal_after_coupon(self):
        order = OrderStore().create("ann", [{"sku": "WIDGET-L", "quantity": 2}], coupon="VIP25")
        self.assertEqual(order["discount"], 1500)
        self.assertEqual(order["shipping"], 599)
        self.assertEqual(order["total"], 5998 - 1500 + 599)

    def test_gift_wrap_total_is_whole_cents(self):
        order = OrderStore().create("ann", [{"sku": "GIFT-WRAP", "quantity": 1}])
        self.assertEqual(order["subtotal"], 499)
        self.assertEqual(order["total"], 499 + 599)

    def test_ids_increase(self):
        store = OrderStore()
        a = store.create("ann", [{"sku": "WIDGET-S", "quantity": 1}])
        b = store.create("bob", [{"sku": "WIDGET-S", "quantity": 1}])
        self.assertEqual(b["id"], a["id"] + 1)

    def test_unknown_sku_refused(self):
        with self.assertRaises(ValidationError):
            OrderStore().create("ann", [{"sku": "NOPE", "quantity": 1}])

    def test_empty_order_refused(self):
        with self.assertRaises(ValidationError):
            OrderStore().create("ann", [])

    def test_page_size_is_respected(self):
        page = store_with(25).list(page=1, per_page=10)
        self.assertEqual(len(page["orders"]), 10)
        self.assertEqual(page["pages"], 3)
        self.assertEqual(page["total"], 25)


if __name__ == "__main__":
    unittest.main()
