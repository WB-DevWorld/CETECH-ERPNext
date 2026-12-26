"""The copy of a shop's orders, against a stand-in shop on this machine. No WordPress and no network needed."""

import base64
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import copy_orders

KEY, SECRET = "ck_stand_in_only", "cs_stand_in_only"


def order(number, **more):
    return {
        "id": number,
        "number": str(number),
        "status": "completed",
        "currency": "GHS",
        "date_created": f"2026-{1 + number % 3:02d}-10T09:00:00",
        "total": "117.00",
        "total_tax": "17.00",
        "shipping_total": "15.00",
        "payment_method": "cod",
        "created_via": "checkout",
        "billing": {"first_name": "Ama", "last_name": "Stand-In", "email": "ama@example.test", "city": "Accra"},
        "shipping": {},
        "customer_note": "",
        "line_items": [{"id": number * 10, "product_id": 7, "sku": "W-HAMMER", "name": "Hammer", "quantity": 2,
                        "subtotal": "90.00", "total": "90.00", "total_tax": "0.00"}],  # fmt: skip
        "shipping_lines": [{"id": number * 10 + 1, "method_title": "Delivery in Ghana", "total": "15.00"}],
        "refunds": [],
        **more,
    }


class StandIn:
    """What the stand-in shop holds, and how it misbehaves when a test asks it to."""

    def __init__(self):
        self.orders = [order(n) for n in range(1, 251)]
        self.orders[4]["refunds"] = [{"id": 900, "reason": "damaged", "total": "-45.00"}]
        self.orders[6]["customer_note"] = "=HYPERLINK(\"https://example.test\")"
        for made_at_a_till in self.orders[:40]:
            made_at_a_till["created_via"] = "pos"
        for by_woocommerces_till in self.orders[40:42]:
            by_woocommerces_till["created_via"] = "pos-rest-api"
        for by_the_till_plugin in self.orders[42:47]:
            by_the_till_plugin["created_via"] = ""
            by_the_till_plugin["meta_data"] = [{"id": 1, "key": "_vtp_outlet_id", "value": "1"}, {"id": 2, "key": "_is_vitepos", "value": "Y"}]
        self.orders[47]["meta_data"] = [{"id": 3, "key": "_is_vitepos", "value": "N"}]
        self.binned = [order(400, status="trash")]
        self.refunds = {5: [{"id": 900, "amount": "45.00", "reason": "damaged", "date_created": "2026-03-01T10:00:00"}]}
        self.customers = [{"id": n, "email": f"c{n}@example.test", "meta_data": [{"key": "group", "value": "trade"}]}
                          for n in range(1, 4)]  # fmt: skip
        self.coupons = [{"id": 1, "code": "welcome"}]
        self.challenge = self.send_on = False
        self.says_more = 0
        self.busy_once = False
        self.methods = set()


def handler_for(shop):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status, body, headers=None, kind="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            shop.methods.add("GET")
            parts = urlsplit(self.path)
            asked = {k: v[0] for k, v in parse_qs(parts.query).items()}
            if shop.send_on:
                return self._send(302, b"", {"Location": "http://elsewhere.example.test/wp-json/wc/v3/orders"})
            if shop.challenge:
                return self._send(403, b"<html><title>Just a moment...</title></html>", {"cf-mitigated": "challenge"}, "text/html")
            expected = "Basic " + base64.b64encode(f"{KEY}:{SECRET}".encode()).decode()
            if self.headers.get("Authorization") != expected:
                return self._send(401, {"code": "woocommerce_rest_cannot_view"})
            if shop.busy_once:
                shop.busy_once = False
                return self._send(503, {"code": "busy"}, {"Retry-After": "0"})
            path = parts.path.removeprefix("/shop/wp-json/wc/v3/")
            if path == "orders":
                records = shop.binned if asked.get("status") == "trash" else shop.orders
            elif path.startswith("orders/") and path.endswith("/refunds"):
                records = shop.refunds.get(int(path.split("/")[1]), [])
            elif path == "customers":
                records = shop.customers
            elif path == "coupons":
                records = shop.coupons
            else:
                return self._send(404, {"code": "rest_no_route"})
            size, page = int(asked.get("per_page", 10)), int(asked.get("page", 1))
            total = len(records) + (shop.says_more if path == "orders" and asked.get("status") != "trash" else 0)
            headers = {"X-WP-Total": str(total), "X-WP-TotalPages": str(max(1, -(-len(records) // size)))}
            self._send(200, records[(page - 1) * size : page * size], headers)

        def do_POST(self):
            shop.methods.add("POST")
            self._send(405, {})

        do_PUT = do_DELETE = do_PATCH = do_POST

    return Handler


class CopyTest(unittest.TestCase):
    def setUp(self):
        self.shop = StandIn()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(self.shop))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.out = Path(held.name)
        self.address = f"http://127.0.0.1:{self.server.server_address[1]}/shop"
        self.said = []

    def run_copy(self, *more, key=KEY):
        import os
        from unittest.mock import patch

        with patch.dict(os.environ, {"WOO_KEY": key, "WOO_SECRET": SECRET}), patch.object(copy_orders, "WAITS", (0,)):
            return copy_orders.main([self.address, "--out", str(self.out), "--pause", "0", *more], say=self.said.append)

    def folder(self):
        (folder,) = list(self.out.iterdir())
        return folder

    def lines(self, name):
        return (self.folder() / name).read_text(encoding="utf-8").splitlines()

    def test_every_order_is_kept_and_the_counts_agree(self):
        self.assertEqual(self.run_copy(), 0, self.said)
        self.assertEqual(len(self.lines("orders.jsonl")), 250)
        self.assertEqual(json.loads(self.lines("orders.jsonl")[0])["id"], 1)
        self.assertEqual(json.loads(self.lines("orders.jsonl")[-1])["id"], 250)
        self.assertEqual(len(self.lines("binned.jsonl")), 1)
        self.assertEqual(len(self.lines("customers.jsonl")), 3)
        self.assertEqual(json.loads(self.lines("customers.jsonl")[0])["meta_data"][0]["value"], "trade")
        summary = json.loads((self.folder() / "SUMMARY.json").read_text())
        self.assertTrue(all(told["agrees"] for told in summary["lists"].values()), summary["lists"])
        self.assertEqual(summary["orders"]["by_state"], {"completed": 250})
        self.assertEqual(sum(m["orders"] for m in summary["orders"]["by_month_and_currency"].values()), 250)
        self.assertEqual(summary["orders"]["refunded_by_currency"], {"GHS": "45.00"})
        self.assertEqual(summary["orders"]["by_how_it_was_made"], {"(not said)": 5, "checkout": 203, "pos": 40, "pos-rest-api": 2})
        # A till's sales are counted by the till's own mark; a word nobody has read on a shop is not taken for one.
        self.assertEqual(summary["orders"]["sold_at_the_shops_own_till"], {"_is_vitepos": 5, "pos-rest-api": 2})
        self.assertEqual(summary["orders"]["first_order"]["id"], 1)
        self.assertEqual(summary["orders"]["last_order"]["id"], 250)

    def test_it_only_ever_asks(self):
        self.run_copy()
        self.assertEqual(self.shop.methods, {"GET"})

    def test_a_refund_is_kept_with_its_order_number(self):
        self.run_copy()
        (refund,) = [json.loads(line) for line in self.lines("refunds.jsonl")]
        self.assertEqual((refund["order_id"], refund["amount"]), (5, "45.00"))
        self.assertIn("5,900,", self.lines("refunds.csv")[1])

    def test_the_tables_hold_each_order_and_each_line(self):
        self.run_copy()
        self.assertEqual(len(self.lines("orders.csv")), 251)
        self.assertEqual(len(self.lines("order_lines.csv")), 1 + 250 * 2)
        self.assertIn("W-HAMMER", self.lines("order_lines.csv")[1])
        self.assertIn("delivery", self.lines("order_lines.csv")[2])

    def test_what_a_customer_typed_is_never_a_formula_in_the_table(self):
        self.run_copy()
        row = self.lines("orders.csv")[7]
        self.assertIn("'=HYPERLINK", row)
        self.assertIn('"=HYPERLINK', self.lines("orders.jsonl")[6].replace("\\", ""), "the JSON keeps it as typed")

    def test_the_key_is_written_nowhere(self):
        self.run_copy()
        for path in self.folder().iterdir():
            text = path.read_text(encoding="utf-8", errors="replace")
            self.assertNotIn(SECRET, text, path.name)
            self.assertNotIn(KEY, text, path.name)
        self.assertNotIn(SECRET, "\n".join(self.said))

    def test_nothing_personal_is_printed(self):
        self.run_copy()
        self.assertNotIn("example.test", "\n".join(self.said))
        self.assertNotIn("Ama", "\n".join(self.said))

    def test_check_says_whole_then_finds_a_changed_file(self):
        self.run_copy()
        folder = self.folder()
        self.assertEqual(copy_orders.main(["--check", str(folder)], say=self.said.append), 0)
        with open(folder / "orders.jsonl", "a", encoding="utf-8") as handle:
            handle.write("{}\n")
        self.assertEqual(copy_orders.main(["--check", str(folder)], say=self.said.append), 1)
        self.assertTrue(any("CHANGED  orders.jsonl" in line for line in self.said))

    def test_a_shop_that_says_it_has_more_than_it_gave_ends_with_1(self):
        self.shop.says_more = 3
        self.assertEqual(self.run_copy(), 1)
        self.assertTrue(any("NOT whole: orders" in line for line in self.said), self.said)
        self.assertEqual(copy_orders.main(["--check", str(self.folder())], say=self.said.append), 1)

    def test_a_busy_shop_is_asked_again(self):
        self.shop.busy_once = True
        self.assertEqual(self.run_copy(), 0, self.said)
        self.assertEqual(len(self.lines("orders.jsonl")), 250)

    def test_a_challenge_page_is_named_for_what_it_is(self):
        self.shop.challenge = True
        self.assertEqual(self.run_copy(), 2)
        self.assertIn("challenge page", self.said[-1])

    def test_a_wrong_key_is_refused_in_words(self):
        self.assertEqual(self.run_copy(key="ck_wrong"), 2)
        self.assertIn("refused the key", self.said[-1])

    def test_the_key_is_not_carried_to_another_address(self):
        self.shop.send_on = True
        self.assertEqual(self.run_copy(), 2)
        self.assertIn("another address", self.said[-1])

    def test_an_address_without_https_is_refused(self):
        with self.assertRaises(copy_orders.Refused):
            copy_orders.Shop("http://shop.example.test", KEY, SECRET)

    def test_a_folder_inside_a_git_repository_is_refused(self):
        subprocess.run(["git", "init", "-q", str(self.out)], check=True)
        inside = self.out / "private"
        inside.mkdir()
        self.out = inside
        self.assertEqual(self.run_copy(), 2)
        self.assertIn("git repository", self.said[-1])
        self.assertEqual(list(inside.iterdir()), [])

    def test_the_folder_is_its_owners_alone(self):
        self.run_copy()
        self.assertEqual(self.folder().stat().st_mode & 0o077, 0)
        self.assertEqual((self.folder() / "orders.jsonl").stat().st_mode & 0o077, 0)


if __name__ == "__main__":
    unittest.main()
