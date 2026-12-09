"""In-memory order store."""

import math
import threading

from orders import catalog, money


class ValidationError(ValueError):
    pass


class OrderStore:
    def __init__(self):
        self._lock = threading.Lock()
        self._orders = {}
        self._next_id = 1

    def create(self, customer, items, coupon=None, tags=()):
        if not customer or not isinstance(customer, str):
            raise ValidationError("customer is required")
        if not items:
            raise ValidationError("an order needs at least one item")
        for item in items:
            if "sku" not in item or "quantity" not in item:
                raise ValidationError("each item needs a sku and a quantity")
            if not isinstance(item["quantity"], int):
                raise ValidationError("quantity must be a whole number")
            if item["quantity"] < 1:
                raise ValidationError("quantity must be at least 1")
            try:
                catalog.price_of(item["sku"])
            except KeyError as e:
                raise ValidationError(str(e.args[0]))
        try:
            percent = catalog.coupon_percent(coupon)
        except KeyError as e:
            raise ValidationError(str(e.args[0]))

        subtotal = money.subtotal_cents(items)
        discount = money.discount_cents(subtotal, percent)
        shipping = money.shipping_cents(subtotal)
        order = {
            "customer": customer,
            "items": [{"sku": i["sku"], "quantity": i["quantity"]} for i in items],
            "coupon": coupon,
            "tags": set(tags),
            "subtotal": subtotal,
            "discount": discount,
            "shipping": shipping,
            "total": subtotal - discount + shipping,
        }
        with self._lock:
            order["id"] = self._next_id
            self._next_id += 1
            self._orders[order["id"]] = order
        return order

    def get(self, order_id):
        return self._orders[order_id]

    def count(self):
        return len(self._orders)

    def list(self, page=1, per_page=10):
        ordered = [self._orders[k] for k in sorted(self._orders)]
        pages = math.ceil(len(ordered) / per_page)
        start = page * per_page
        return {
            "page": page,
            "per_page": per_page,
            "pages": pages,
            "total": len(ordered),
            "orders": ordered[start:start + per_page],
        }


def seeded_store():
    """A store with a few sample orders, used by the dev server."""
    store = OrderStore()
    customers = ["ann", "bob", "cara", "dev", "eli", "fay", "gus", "hana", "ivan", "jo", "kim", "lee"]
    skus = ["WIDGET-S", "WIDGET-M", "WIDGET-L", "CABLE-USB"]
    for n, name in enumerate(customers):
        store.create(name, [{"sku": skus[n % len(skus)], "quantity": 1 + n % 3}])
    return store
