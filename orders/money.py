"""Order arithmetic. Every amount is an integer number of cents."""

from orders import catalog

SHIPPING_CENTS = 599
FREE_SHIPPING_FROM_CENTS = 5000


def subtotal_cents(items):
    return sum(catalog.price_of(item["sku"]) * item["quantity"] for item in items)


def discount_cents(subtotal, percent):
    return (subtotal * percent + 50) // 100


def shipping_cents(amount):
    return 0 if amount >= FREE_SHIPPING_FROM_CENTS else SHIPPING_CENTS


def format_cents(cents):
    return f"${cents / 100:.2f}"
