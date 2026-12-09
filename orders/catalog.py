"""What the shop sells. All prices are in cents."""

PRICES = {
    "WIDGET-S": 1299,
    "WIDGET-M": 1999,
    "WIDGET-L": 2999,
    "WIDGET-XL": 4499,
    "CABLE-USB": 899,
    "GIFT-WRAP": 4.99,
}

# Coupon code -> percent off the item subtotal.
COUPONS = {
    "WELCOME10": 10,
    "SPRING15": 15,
    "VIP25": 25,
}


def price_of(sku):
    if sku not in PRICES:
        raise KeyError(f"unknown sku: {sku}")
    return PRICES[sku]


def coupon_percent(code):
    if code is None:
        return 0
    if code not in COUPONS:
        raise KeyError(f"unknown coupon: {code}")
    return COUPONS[code]
