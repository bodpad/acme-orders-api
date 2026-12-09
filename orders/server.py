"""HTTP layer for the orders service."""

import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from orders.store import ValidationError, seeded_store

ORDER_PATH = re.compile(r"^/orders/(\d+)$")


def _serialize(order):
    out = dict(order)
    out["tags"] = list(order["tags"])
    return out


def handle(store, method, raw_path, body=None):
    """Answer one request. Returns (status, payload)."""
    url = urlparse(raw_path)
    query = parse_qs(url.query)

    if method == "GET" and url.path == "/health":
        return 200, {"status": "ok"}

    if method == "GET" and url.path == "/orders":
        try:
            page = int(query.get("page", ["1"])[0])
            per_page = int(query.get("per_page", ["10"])[0])
        except ValueError:
            return 400, {"error": "page and per_page must be numbers"}
        result = store.list(page=page, per_page=per_page)
        result["orders"] = [_serialize(o) for o in result["orders"]]
        return 200, result

    match = ORDER_PATH.match(url.path)
    if method == "GET" and match:
        return 200, _serialize(store.get(int(match.group(1))))

    if method == "POST" and url.path == "/orders":
        try:
            data = json.loads(body or b"{}")
        except json.JSONDecodeError:
            return 400, {"error": "body must be JSON"}
        try:
            order = store.create(
                data.get("customer"),
                data.get("items") or [],
                coupon=data.get("coupon"),
                tags=data.get("tags") or [],
            )
        except ValidationError as e:
            return 422, {"error": str(e)}
        return 201, _serialize(order)

    return 404, {"error": "not found"}


def make_handler(store):
    class Handler(BaseHTTPRequestHandler):
        def _respond(self, method):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else None
            try:
                status, payload = handle(store, method, self.path, body)
            except Exception as e:  # noqa: BLE001
                self.log_error("unhandled error: %r", e)
                status, payload = 500, {"error": "internal server error"}
            data = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self._respond("GET")

        def do_POST(self):
            self._respond("POST")

    return Handler


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), make_handler(seeded_store()))
    print(f"acme-orders-api on http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
