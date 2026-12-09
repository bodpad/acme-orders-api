import json
import unittest

from orders.server import handle
from orders.store import OrderStore


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.store = OrderStore()

    def post(self, payload):
        return handle(self.store, "POST", "/orders", json.dumps(payload).encode())

    def test_health(self):
        self.assertEqual(handle(self.store, "GET", "/health"), (200, {"status": "ok"}))

    def test_create_order(self):
        status, body = self.post({"customer": "ann", "items": [{"sku": "WIDGET-M", "quantity": 1}]})
        self.assertEqual(status, 201)
        self.assertEqual(body["total"], 1999 + 599)

    def test_create_with_coupon(self):
        status, body = self.post({
            "customer": "ann",
            "items": [{"sku": "WIDGET-L", "quantity": 10}],
            "coupon": "WELCOME10",
        })
        self.assertEqual(status, 201)
        self.assertEqual(body["discount"], 2999)

    def test_tags_are_returned(self):
        status, body = self.post({
            "customer": "ann",
            "items": [{"sku": "WIDGET-S", "quantity": 1}],
            "tags": ["priority", "gift"],
        })
        self.assertEqual(status, 201)
        self.assertEqual(body["tags"], ["gift", "priority"])

    def test_get_order(self):
        _, created = self.post({"customer": "bob", "items": [{"sku": "WIDGET-S", "quantity": 1}]})
        status, body = handle(self.store, "GET", f"/orders/{created['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(body["customer"], "bob")

    def test_bad_json(self):
        status, _ = handle(self.store, "POST", "/orders", b"{oops")
        self.assertEqual(status, 400)

    def test_unknown_coupon(self):
        status, _ = self.post({"customer": "ann", "items": [{"sku": "WIDGET-S", "quantity": 1}], "coupon": "FREE"})
        self.assertEqual(status, 422)

    def test_non_positive_quantity_refused(self):
        for quantity in (-2, 0):
            status, _ = self.post({"customer": "x", "items": [{"sku": "WIDGET-S", "quantity": quantity}]})
            self.assertEqual(status, 422)
        self.assertEqual(self.store.count(), 0)

    def test_list_orders(self):
        for name in ["ann", "bob", "cara"]:
            self.post({"customer": name, "items": [{"sku": "WIDGET-S", "quantity": 1}]})
        status, body = handle(self.store, "GET", "/orders?page=1&per_page=2")
        self.assertEqual(status, 200)
        self.assertEqual(body["pages"], 2)


if __name__ == "__main__":
    unittest.main()
