# acme-orders-api

The orders service behind the Acme Widgets shop. Python 3.11+, standard library only.

## Run

```bash
python -m orders.server            # http://localhost:8000
PORT=9000 python -m orders.server
```

## Test

```bash
python -m unittest discover -s tests -v
```

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | `{"status": "ok"}` |
| GET | `/orders?page=1&per_page=10` | One page of orders, newest last. `page` starts at 1 |
| GET | `/orders/{id}` | One order, 404 if there is none |
| POST | `/orders` | Create an order: `{"customer": "...", "items": [{"sku": "...", "quantity": 1}], "coupon": "WELCOME10", "tags": ["gift"]}` |

## Pricing rules

- Catalog prices are in **cents** (`orders/catalog.py`); every amount the API returns is in cents.
- A coupon takes a percentage off the item subtotal; amounts are rounded to the nearest cent.
- Shipping is $5.99, free when the subtotal **after the coupon** is $50.00 or more.
- `total = subtotal - discount + shipping`.

## Layout

| Path | What it is |
|---|---|
| `orders/catalog.py` | SKUs, prices and coupons |
| `orders/money.py` | Subtotal, discount and shipping arithmetic |
| `orders/store.py` | In-memory order store, pagination, order creation |
| `orders/server.py` | HTTP layer (`http.server`) |
