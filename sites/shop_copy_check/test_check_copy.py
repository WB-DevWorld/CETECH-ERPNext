"""The check of a shop's copy, against two stand-in shops on this machine. No WordPress and no network needed."""

import base64
import io
import json
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_copy

KEY, SECRET = "ck_stand_in_only", "cs_stand_in_only"
LIVE_SECRET = "sk_" + "live_" + "0123456789abcdefghij"  # put together here, so that no file holds what looks like a key
PICTURE = b"\x89PNG\r\n\x1a\n" + b"0" * 64


class StandIn:
    """A stand-in shop: what it holds, and how it misbehaves when a test asks it to."""

    def __init__(self, prefix=""):
        self.prefix, self.address, self.methods, self.saw_key, self.keyed_asked = prefix, None, set(), False, []
        self.says_it_is = None
        self.front = "<html><head><meta name='robots' content='noindex, nofollow' /></head><body>Shop</body></html>"
        self.product_page = "<html><body>A product</body></html>"
        self.robots = "User-agent: *\nDisallow: /\n"
        self.namespaces = ["wp/v2", "wc/v3", "wc/store/v1", "theme/v1"]
        self.count, self.changed, self.gone, self.pictures_at = 250, {}, set(), None
        self.challenge = self.closed_to_visitors = self.index_closed = self.password_page = self.files_closed = False
        self.described, self.offered = {}, ["cod"]
        self.let_in, self.strangers_refused = None, 0
        self.no_picture = set()
        self.slow_for = self.asked = 0
        self.front_goes_to = None
        self.gateways = [
            {"id": "cod", "enabled": True, "settings": {"title": {"value": "Pay on delivery"}}},
            {"id": "card_plugin", "enabled": False, "settings": {"testmode": {"value": "yes"}, "secret_key": {"value": ""}}},
        ]
        self.hooks = {"active": [], "paused": [], "disabled": [{"topic": "order.created", "delivery_url": "https://old.example/hook?token=hook-token-1"}]}
        self.mails = {"email_new_order": "yes", "email_customer_processing_order": "yes", "email_cancelled_order": "no"}
        self.zone_methods = {0: [], 1: [{"method_id": "flat_rate", "enabled": True}, {"method_id": "local_pickup", "enabled": True}]}
        self.orders = [{"id": 54000 + n, "billing": {"first_name": "Ama", "last_name": "Stand-In", "email": "ama@example.test",
                                                     "phone": "0240000000"}} for n in range(1, 31)]  # fmt: skip

    def product(self, number):
        price = self.changed.get(number, "4500")
        return {
            "id": number, "name": f"Hammer {number}", "sku": str(number), "type": "simple",
            "permalink": f"{self.address}/product/{number}/",
            "prices": {"price": price, "regular_price": price, "sale_price": price, "currency_code": "GHS", "currency_minor_unit": 2},
            "images": [] if number in self.no_picture else [{"src": f"{self.pictures_at or self.address}/wp-content/uploads/p{number}.png"}],
            "categories": [{"id": 5}], "variations": [], "description": self.described.get(number, "<p>A hammer.</p>"),
            "meta_data": [{"id": 1, "key": "_shown_when_shared", "value": f"{self.pictures_at or self.address}/wp-content/uploads/p{number}.png"}],
        }  # fmt: skip

    def numbers(self):
        return [n for n in range(1, self.count + 1) if n not in self.gone]


def handler_for(shop):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status, body, headers=None, kind="application/json"):
            data = body if isinstance(body, bytes) else (body.encode() if isinstance(body, str) else json.dumps(body).encode())
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            shop.methods.add("POST")
            self._send(405, {})

        do_PUT = do_DELETE = do_PATCH = do_POST

        def do_GET(self):
            shop.methods.add("GET")
            shop.asked += 1
            time.sleep(shop.slow_for)
            parts = urlsplit(self.path)
            asked = {k: v[0] for k, v in parse_qs(parts.query).items()}
            if self.headers.get("Authorization"):
                shop.saw_key = True
            if not parts.path.startswith(shop.prefix):
                return self._send(404, "not this shop", kind="text/html")
            path = parts.path[len(shop.prefix):] or "/"
            # A web server in front that asks a name and a password of everybody, except at the door for keys.
            if shop.let_in and not path.startswith("/wp-json/wc/v3/"):
                if self.headers.get("Authorization") != "Basic " + base64.b64encode(":".join(shop.let_in).encode()).decode():
                    shop.strangers_refused += 1
                    return self._send(401, "<html><title>401 Authorization Required</title></html>",
                                      {"WWW-Authenticate": 'Basic realm="Private"', "X-Robots-Tag": "noindex, nofollow"}, "text/html")  # fmt: skip
            if shop.challenge:
                return self._send(403, "<html><title>Just a moment...</title></html>", {"cf-mitigated": "challenge"}, "text/html")
            closed_here = not path.startswith(("/wp-json/", "/wp-content/")) or (shop.files_closed and path.startswith("/wp-content/"))
            if shop.password_page and closed_here and path != "/robots.txt":
                if asked.get("password-protected") != "login":
                    return self._send(302, "", {"Location": shop.address + "/?password-protected=login"}, "text/html")
                return self._send(200, "<html><head><meta name='robots' content='noindex' /></head><body><form method='post'>"
                                       "<input type='password' name='pwd' /></form></body></html>", kind="text/html")  # fmt: skip
            if path == "/":
                if shop.front_goes_to:
                    return self._send(302, "", {"Location": shop.front_goes_to}, "text/html")
                return self._send(200, shop.front, kind="text/html")
            if path == "/wp-login.php":
                return self._send(200, "<html><body>Sign in</body></html>", kind="text/html")
            if path == "/robots.txt":
                return self._send(200, shop.robots, kind="text/plain")
            if path.startswith("/product/"):
                return self._send(200, shop.product_page, kind="text/html")
            if path.startswith("/wp-content/uploads/"):
                return self._send(200, PICTURE, kind="image/png")
            if path == "/wp-json/":
                if shop.index_closed:
                    return self._send(401, {"code": "rest_not_logged_in"})
                mine = shop.says_it_is or shop.address
                return self._send(200, {"name": "Stand-in", "url": mine, "home": mine, "namespaces": shop.namespaces})
            if shop.closed_to_visitors and path.startswith("/wp-json/wc/store/"):
                return self._send(404, {"code": "rest_no_route"})
            if path == "/wp-json/wc/store/v1/cart":
                return self._send(200, {"items": [], "payment_methods": shop.offered})
            if path == "/wp-json/wc/store/v1/products/categories":
                return self._send(200, [{"id": 5}], {"X-WP-Total": "7"})
            if path == "/wp-json/wc/store/v1/products":
                numbers = shop.numbers()
                if "include" in asked:
                    rows = [shop.product(int(n)) for n in asked["include"].split(",") if int(n) in numbers]
                else:
                    page = int(asked.get("page", 1))
                    rows = [shop.product(n) for n in numbers[(page - 1) * 10: page * 10]]
                return self._send(200, rows, {"X-WP-Total": str(len(numbers)), "X-WP-TotalPages": str(-(-len(numbers) // 10))})
            if path.startswith("/wp-json/wc/v3/"):
                expected = "Basic " + base64.b64encode(f"{KEY}:{SECRET}".encode()).decode()
                if self.headers.get("Authorization") != expected:
                    return self._send(401, {"code": "woocommerce_rest_cannot_view"})
                what = path[len("/wp-json/wc/v3/"):]
                shop.keyed_asked.append(what)
                if what == "system_status":
                    return self._send(200, {
                        "environment": {"home_url": shop.says_it_is or shop.address, "site_url": shop.says_it_is or shop.address,
                                        "version": "11.4.1", "wp_version": "7.2", "php_version": "8.3.1", "wp_cron": True},
                        "database": {"wc_database_version": "11.4.1"},
                        "active_plugins": [{"plugin": "woocommerce/woocommerce.php", "name": "WooCommerce", "version": "11.4.1"}],
                        "inactive_plugins": [], "dropins_mu_plugins": {"dropins": [], "mu_plugins": [{"plugin": "stop-mail.php", "name": "Stop mail"}]},
                        "theme": {"name": "Stand-in theme", "version": "8.0"}, "settings": {"currency": "GHS", "HPOS_enabled": True},
                        "post_type_counts": [{"type": "product", "count": "250"}],
                    })  # fmt: skip
                if what == "payment_gateways":
                    return self._send(200, shop.gateways)
                if what == "webhooks":
                    return self._send(200, shop.hooks[asked.get("status", "active")])
                if what == "settings":
                    return self._send(200, [{"id": "general"}] + [{"id": name} for name in shop.mails])
                if what.startswith("settings/"):
                    return self._send(200, [{"id": "enabled", "value": shop.mails[what.split("/")[1]]}])
                if what == "shipping/zones":
                    return self._send(200, [{"id": n} for n in shop.zone_methods if n])
                if what.startswith("shipping/zones/"):
                    return self._send(200, shop.zone_methods[int(what.split("/")[2])])
                if what == "products/categories":
                    return self._send(200, [{"id": 5}], {"X-WP-Total": "7"})
                if what == "products":
                    if "include" in asked:
                        rows = [dict(shop.product(int(n)), price="45.00", regular_price="45.00", sale_price="", variations=[])
                                for n in asked["include"].split(",") if int(n) in shop.numbers()]  # fmt: skip
                        return self._send(200, rows)
                    if "page" in asked:
                        numbers = shop.numbers()[(int(asked["page"]) - 1) * 10: int(asked["page"]) * 10]
                        return self._send(200, [shop.product(n) for n in numbers], {"X-WP-Total": str(len(shop.numbers()))})
                    return self._send(200, [{"id": 250}], {"X-WP-Total": str(len(shop.numbers()))})
                if what == "orders":
                    rows = [] if "after" in asked else [dict(order, number=str(order["id"])) for order in shop.orders[-1:]]
                    return self._send(200, rows, {"X-WP-Total": str(0 if "after" in asked else len(shop.orders))})
                if what == "customers":
                    return self._send(200, [], {"X-WP-Total": "12"})
                if what == "reports/orders/totals":
                    return self._send(200, [{"slug": "processing", "total": 3}, {"slug": "completed", "total": 27}])
            return self._send(404, {"code": "rest_no_route"})

    return Handler


class TwoShops(unittest.TestCase):
    def setUp(self):
        self.live, self.copy = StandIn("/gh"), StandIn()
        for shop in (self.live, self.copy):
            server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(shop))
            threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()  # stops at once, not after half a second
            self.addCleanup(server.shutdown)
            self.addCleanup(server.server_close)
            shop.address = f"http://127.0.0.1:{server.server_address[1]}{shop.prefix}"

    def check(self, *more, live=True, key=KEY, let_in=None):
        out = io.StringIO()
        argv = ["--copy", self.copy.address, "--pause", "0", "--live-pause", "0", "--sample", "5", *more]
        if live:
            argv += ["--live", self.live.address]
        code = check_copy.run(check_copy.arguments(argv), out=out, key=key, secret=SECRET, let_in=let_in)
        return code, out.getvalue()

    def line(self, text, code):
        return next(line for line in text.splitlines() if line[10:14].strip() == code)

    def test_a_good_copy_is_fine_everywhere_a_machine_can_tell(self):
        code, text = self.check("--copied-at", "2026-12-27T15:00:00")
        self.assertEqual(code, 0, text)
        self.assertNotIn("WRONG  ", text.replace("0 WRONG", ""))
        for fine in ("A1", "A2", "A3", "A4", "A5", "B1", "B2", "B3", "B4", "B5", "B6", "C1", "C2", "C3", "C4", "C6"):
            self.assertIn("fine", self.line(text, fine), fine)
        self.assertIn("50 products", self.line(text, "B4"))
        self.assertIn("LOOK", self.line(text, "C5"))
        self.assertIn("2 of WooCommerce's 3 e-mails", self.line(text, "C5"))
        self.assertIn("stop-mail.php", text)
        self.assertIn("30 orders and 12 accounts", self.line(text, "C7"))
        self.assertIn("Orders placed on the copy since 2026-12-27T15:00:00: 0", text)
        self.assertIn("3 processing", text)

    def test_it_only_asks_and_the_key_never_goes_to_the_live_shop(self):
        self.check()
        self.assertEqual(self.copy.methods, {"GET"})
        self.assertEqual(self.live.methods, {"GET"})
        self.assertTrue(self.copy.saw_key)
        self.assertFalse(self.live.saw_key)

    def test_nothing_secret_or_personal_is_printed(self):
        self.copy.gateways[1]["settings"]["secret_key"]["value"] = LIVE_SECRET
        self.copy.hooks["active"] = [{"topic": "order.created", "delivery_url": "https://stranger.example/in?token=hook-token-2"}]
        _, text = self.check()
        for never in (KEY, SECRET, LIVE_SECRET, "hook-token", "Ama", "Stand-In", "ama@example.test", "0240000000"):
            self.assertNotIn(never, text)

    def test_a_copy_that_still_says_it_is_the_live_shop_gets_no_key(self):
        self.copy.says_it_is = self.live.address
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("WRONG", self.line(text, "A2"))
        self.assertIn("LIVE", self.line(text, "A2"))
        self.assertFalse(self.copy.saw_key)
        self.assertIn("NOT RUN", self.line(text, "C1"))

    def test_a_front_page_that_sends_on_to_the_live_shop(self):
        self.copy.front_goes_to = self.live.address + "/"
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("That is the live shop", self.line(text, "A1"))

    def test_open_to_search_engines_and_reporting_its_visitors(self):
        self.copy.front = "<html><head><script src='https://www.googletagmanager.com/gtm.js'></script></head></html>"
        self.copy.robots = "User-agent: *\nDisallow: /wp-admin/\n"
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("WRONG", self.line(text, "A3"))
        self.assertIn("Google Tag Manager", self.line(text, "A4"))

    def test_pages_that_still_use_the_live_shops_address(self):
        live = self.live.address.split("://")[1]
        self.copy.product_page = f"<form action='http://{live}/checkout/'></form><script>var u = \"http:\\/\\/{live.replace('/', chr(92) + '/')}\\/x\";</script>"
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("1 in forms, 1 in scripts", self.line(text, "A5"))
        self.copy.product_page = f"<a href='http://{live}/about/'>About</a><meta property='og:image' content='http://{live}/a.png' />"
        code, text = self.check()
        self.assertEqual(code, 0)
        self.assertIn("LOOK", self.line(text, "A5"))
        self.assertIn("2 plain links or descriptions", self.line(text, "A5"))

    def test_an_address_that_only_contains_the_live_one_is_not_the_live_one(self):
        out = io.StringIO()
        report = check_copy.Report(out)
        copy, live = check_copy.Door("https://staging.shop.example"), check_copy.Door("https://shop.example/gh")
        check_copy.leans_on_live(copy, live, ["<img src='https://staging.shop.example/gh/a.png'><a href='https://shop.example/ghana'>x</a>"], report)
        self.assertIn("fine", out.getvalue())
        check_copy.leans_on_live(copy, live, ["<img src='//www.shop.example/gh/a.png'>"], report)
        self.assertIn("1 in pictures and styles", out.getvalue())

    def test_a_product_that_is_gone_is_wrong_and_a_changed_price_is_for_a_person(self):
        self.copy.changed = {1: "5000"}
        code, text = self.check()
        self.assertEqual(code, 0)
        self.assertIn("LOOK", self.line(text, "B4"))
        self.assertIn("Product 1: price, usual price, sale price", text)
        self.copy.gone = {1, 2}
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("2 of 50 products", self.line(text, "B4"))
        self.assertIn("LOOK", self.line(text, "B2"))

    def test_pictures_served_by_the_live_shop_are_found(self):
        self.copy.pictures_at = self.live.address
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("LIVE shop's files", self.line(text, "B5"))

    def test_a_copy_closed_to_visitors_is_compared_through_its_key(self):
        self.copy.closed_to_visitors = True
        code, text = self.check()
        self.assertEqual(code, 0, text)
        for fine in ("B2", "B3", "B4", "B5"):
            self.assertIn("fine", self.line(text, fine), text)
        code, text = self.check("--no-key", key=None)
        self.assertIn("NOT RUN", self.line(text, "B4"))

    def test_a_method_with_nothing_in_it_is_for_a_person(self):
        self.copy.gateways.append({"id": "pay_at_the_counter", "enabled": True, "settings": {"title": {"value": "Pay at the counter"}}})
        code, text = self.check()
        self.assertEqual(code, 0)
        self.assertIn("LOOK", self.line(text, "C2"))
        self.assertIn("pay_at_the_counter", self.line(text, "C2"))

    def test_a_visitor_sent_to_the_sign_in_page(self):
        self.copy.front_goes_to = self.copy.address + "/wp-login.php"
        code, text = self.check()
        self.assertEqual(code, 0, text)
        self.assertIn("sign-in page", self.line(text, "A1"))
        self.assertIn("fine", self.line(text, "A3"))

    def test_products_without_a_picture_are_counted(self):
        self.copy.no_picture = self.live.no_picture = {1, 2, 3}
        code, text = self.check()
        self.assertEqual(code, 0, text)
        self.assertIn("3 of the 50 products read have no picture at all", self.line(text, "B5"))
        self.live.no_picture = set()
        code, text = self.check()
        self.assertIn("LOOK", self.line(text, "B4"))
        self.assertIn("Product 1: pictures", text)

    def test_pictures_through_a_picture_service_are_told_apart(self):
        copy_place, live_place = self.copy.address.split("://")[1], self.live.address.split("://")[1]
        self.copy.pictures_at = "https://pictures.example/" + copy_place
        code, text = self.check()
        self.assertEqual(code, 0, text)
        self.assertIn("LOOK", self.line(text, "B5"))
        self.assertIn("the copy's own file, served through a picture service", self.line(text, "B5"))
        self.copy.pictures_at = "https://pictures.example/" + live_place
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("LIVE shop's files", self.line(text, "B5"))

    def test_a_method_that_could_charge_real_money(self):
        self.copy.gateways[1].update(enabled=True)
        self.copy.gateways[1]["settings"] = {"testmode": {"value": "no"}, "secret_key": {"value": LIVE_SECRET}}
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("card_plugin", self.line(text, "C2"))
        self.copy.gateways[1]["settings"] = {"testmode": {"value": "yes"}, "secret_key": {"value": "sk_test_abc"}}
        code, text = self.check()
        self.assertEqual(code, 0)
        self.assertIn("fine", self.line(text, "C2"))
        self.copy.gateways[1].update(enabled=False)
        self.copy.gateways[1]["settings"]["secret_key"]["value"] = LIVE_SECRET
        code, text = self.check()
        self.assertEqual(code, 0)
        self.assertIn("LOOK", self.line(text, "C3"))

    def test_a_live_key_beside_the_test_mode_is_one_tick_from_real_money(self):
        """The shape a card plugin's settings have: a tick for test mode, and a pair of keys for each of the two."""
        settings = {"testmode": {"value": "yes"}, "test_secret_key": {"value": "sk_test_abc"}, "test_public_key": {"value": "pk_test_abc"},
                    "live_secret_key": {"value": LIVE_SECRET}, "live_public_key": {"value": ""}}  # fmt: skip
        self.copy.gateways[1].update(enabled=True, settings=settings)
        self.copy.offered = ["cod", "card_plugin"]
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("fine", self.line(text, "C2"))
        self.assertIn("the checkout offers a visitor: card_plugin, cod", text)
        self.assertIn("WRONG", self.line(text, "C3"))
        self.assertIn("One tick in its settings", self.line(text, "C3"))
        self.assertNotIn(LIVE_SECRET, text)
        settings["testmode"]["value"] = ""
        code, text = self.check()
        self.assertIn("WRONG", self.line(text, "C2"))
        settings["testmode"]["value"], settings["live_secret_key"]["value"] = "yes", "sk_test_abc"
        code, text = self.check()
        self.assertEqual(code, 0, text)
        for fine in ("C2", "C3"):
            self.assertIn("fine", self.line(text, fine))

    def test_a_webhook_may_tell_staging_erpnext_and_nobody_else(self):
        self.copy.hooks["active"] = [{"topic": "order.updated", "delivery_url": "https://erp.staging.example/api/method/x"}]
        code, text = self.check("--erpnext", "https://erp.staging.example")
        self.assertEqual(code, 0)
        self.assertIn("all 1 to staging ERPNext", self.line(text, "C4"))
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("order.updated to erp.staging.example", self.line(text, "C4"))

    def test_a_delivery_choice_of_another_maker_is_for_a_person(self):
        self.copy.zone_methods[1].append({"method_id": "courier_plugin", "enabled": True})
        _, text = self.check()
        self.assertIn("courier_plugin", self.line(text, "C6"))

    def test_a_guarded_live_shop_is_said_and_nothing_is_guessed(self):
        self.live.challenge = True
        code, text = self.check()
        self.assertEqual(code, 0)
        for code_ in ("B1", "B2", "B4"):
            self.assertIn("NOT RUN", self.line(text, code_))
        self.assertIn("challenge page", self.line(text, "B1"))

    def test_a_slow_live_shop_is_left_alone(self):
        self.live.slow_for = 0.4
        out = io.StringIO()
        argv = ["--copy", self.copy.address, "--live", self.live.address, "--pause", "0", "--live-pause", "0", "--live-slow", "0.2"]
        code = check_copy.run(check_copy.arguments(argv), out=out, key=KEY, secret=SECRET)
        text = out.getvalue()
        self.assertEqual(code, 0, text)
        self.assertEqual(self.live.asked, 1)
        self.assertIn("asked nothing more", self.line(text, "B4"))
        self.assertIn("the live shop 1 times", text)

    def test_a_usual_run_asks_the_live_shop_five_times(self):
        out = io.StringIO()
        check_copy.run(check_copy.arguments(["--copy", self.copy.address, "--live", self.live.address, "--pause", "0", "--live-pause", "0"]),
                       out=out, key=KEY, secret=SECRET)
        self.assertEqual(self.live.asked, 5, out.getvalue())

    def test_a_new_order_must_get_a_number_erpnext_does_not_hold(self):
        code, text = self.check("--above", "54499")
        self.assertEqual(code, 1)
        self.assertIn("WRONG", self.line(text, "C8"))
        code, text = self.check("--above", "54029")
        self.assertEqual(code, 0)
        self.assertIn("up to at least 54030", self.line(text, "C8"))

    def test_a_copy_whose_orders_were_removed_does_not_show_its_next_number(self):
        self.copy.orders = []
        code, text = self.check("--above", "54499")
        self.assertEqual(code, 0)
        self.assertIn("LOOK", self.line(text, "C8"))
        self.assertIn("above 54499", self.line(text, "C8"))
        self.assertIn("holds 0 orders", self.line(text, "C7"))

    def test_without_a_key_nothing_inside_is_asked(self):
        code, text = self.check("--no-key", key=None)
        self.assertEqual(code, 0)
        self.assertEqual(self.copy.keyed_asked, [])
        self.assertFalse(self.copy.saw_key)
        self.assertIn("NOT RUN", self.line(text, "C1"))

    def test_the_same_address_twice_is_refused(self):
        with self.assertRaises(check_copy.Refused):
            check_copy.run(check_copy.arguments(["--copy", self.live.address, "--live", self.live.address + "/"]), out=io.StringIO(), key=KEY, secret=SECRET)

    def test_facts_are_kept_outside_a_repository_and_two_can_be_compared(self):
        with self.assertRaises(check_copy.Refused):
            self.check("--facts", str(Path(__file__).resolve().parent / "kept"))
        self.assertFalse((Path(__file__).resolve().parent / "kept").exists())
        with tempfile.TemporaryDirectory() as folder:
            self.check("--facts", folder)
            kept = json.loads((Path(folder) / "facts_copy.json").read_text())
            self.assertEqual(kept["WooCommerce"], "11.4.1")
            self.assertEqual(kept["orders"], 30)
            self.assertNotIn(SECRET, json.dumps(kept))
            other = dict(kept, WordPress="7.1", **{"plugins switched on": {"woocommerce/woocommerce.php": {"name": "WooCommerce", "version": "11.3.0"}}})
            (Path(folder) / "facts_live.json").write_text(json.dumps(other))
            out = io.StringIO()
            self.assertEqual(check_copy.compare(Path(folder) / "facts_live.json", Path(folder) / "facts_copy.json", out), 2)
            self.assertIn("WordPress: 7.1 | 7.2", out.getvalue())
            self.assertIn("woocommerce/woocommerce.php: 11.3.0 | 11.4.1", out.getvalue())

    def test_the_facts_of_one_shop_alone(self):
        with tempfile.TemporaryDirectory() as folder:
            out = io.StringIO()
            args = check_copy.arguments(["--facts-of", self.copy.address, "--facts", folder, "--name", "facts_live.json", "--pause", "0"])
            self.assertEqual(check_copy.run(args, out=out, key=KEY, secret=SECRET), 0)
            self.assertEqual(json.loads((Path(folder) / "facts_live.json").read_text())["theme"]["name"], "Stand-in theme")
            self.assertEqual(self.copy.keyed_asked, ["system_status", "orders", "customers"])
            self.assertEqual(self.copy.methods, {"GET"})

    def test_a_closed_shop_shows_one_page_and_that_is_said(self):
        closed = "<html><head><meta name='robots' content='noindex' /></head><body class='woocommerce-coming-soon-default'>Soon</body></html>"
        self.copy.front = self.copy.product_page = closed
        code, text = self.check()
        self.assertEqual(code, 0, text)
        for code_ in ("A4", "A5"):
            self.assertIn("LOOK", self.line(text, code_))
            self.assertIn('"Coming soon" page', self.line(text, code_))
        self.assertIn("--called then reads what their browser called", text)
        self.copy.front = closed.replace("Soon", "<script src='https://stats.wp.com/e.js'></script>")
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("WordPress.com statistics", self.line(text, "A4"))
        self.copy.front, self.copy.front_goes_to = "<html></html>", self.copy.address + "/wp-login.php"
        self.copy.closed_to_visitors = True
        code, text = self.check()
        self.assertIn("Only the shop's sign-in page came", self.line(text, "A4"))

    def test_a_copy_whose_pages_ask_for_a_password(self):
        self.copy.password_page = self.copy.closed_to_visitors = self.copy.index_closed = True
        code, text = self.check()
        self.assertEqual(code, 0, text)
        self.assertIn("asks for a password, whatever is asked for", self.line(text, "A1"))
        self.assertIn("Asked with its key, the shop says this is its own address", self.line(text, "A2"))
        self.assertIn("fine", self.line(text, "A3"))
        for code_ in ("A4", "A5"):
            self.assertIn("password page", self.line(text, code_))
        for fine in ("B2", "B3", "B4", "B5", "B6", "C1", "C2", "C4"):
            self.assertIn("fine", self.line(text, fine), text)
        self.assertEqual(self.copy.keyed_asked[0], "system_status")
        self.copy.files_closed = True
        code, text = self.check()
        self.assertEqual(code, 0, text)
        self.assertIn("a visitor is not given it", self.line(text, "B5"))
        code, text = self.check("--no-key", key=None)
        self.assertIn("NOT RUN", self.line(text, "A2"))
        self.assertIn("With a key the shop itself is asked", self.line(text, "A2"))
        self.assertFalse(self.copy.keyed_asked[len(self.copy.keyed_asked):])

    def test_a_web_server_that_asks_everybody_for_a_name_and_a_password(self):
        self.copy.let_in = ("tester", "let-me-in-1")
        code, text = self.check()
        self.assertEqual(code, 0, text)
        self.assertIn("asks for a name and a password before anything of the shop", self.line(text, "A1"))
        self.assertIn("Asked with its key, the shop says this is its own address", self.line(text, "A2"))
        self.assertIn("fine", self.line(text, "A3"))
        for code_ in ("A4", "A5"):
            self.assertIn("NOT RUN", self.line(text, code_))
        for fine in ("B2", "B3", "B4", "B6", "C1", "C2", "C4"):
            self.assertIn("fine", self.line(text, fine), text)
        self.assertIn("a visitor is not given it", self.line(text, "B5"))

    def test_let_in_the_program_reads_the_pages_behind_the_web_servers_password(self):
        self.copy.let_in = ("tester", "let-me-in-1")
        code, text = self.check(let_in=("tester", "let-me-in-1"))
        self.assertEqual(code, 0, text)
        self.assertIn("A stranger is refused", self.line(text, "A1"))
        self.assertEqual(self.copy.strangers_refused, 1)
        for fine in ("A1", "A2", "A3", "A4", "A5", "B1", "B2", "B3", "B4", "B5", "B6", "C1", "C2", "C4"):
            self.assertIn("fine", self.line(text, fine), text)
        self.assertNotIn("let-me-in-1", text)
        self.assertNotIn("tester", text)
        self.assertFalse(self.live.saw_key)
        self.copy.front = "<html><head><script src='https://www.googletagmanager.com/gtm.js'></script></head></html>"
        code, text = self.check(let_in=("tester", "let-me-in-1"))
        self.assertEqual(code, 1)
        self.assertIn("Google Tag Manager", self.line(text, "A4"))
        code, text = self.check(let_in=("tester", "not-the-password"))
        self.assertIn("refused the ones given", self.line(text, "A1"))
        self.assertIn("NOT RUN", self.line(text, "A4"))
        self.assertIn("fine", self.line(text, "C1"))

    def test_a_closed_index_and_a_shop_that_is_not_the_copy(self):
        self.copy.index_closed, self.copy.says_it_is = True, self.live.address
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("LIVE shop's", self.line(text, "A2"))
        self.assertEqual(self.copy.keyed_asked, ["system_status"])
        self.assertIn("NOT RUN", self.line(text, "C1"))
        self.copy.says_it_is, self.copy.keyed_asked = None, []
        code, text = self.check(key="ck_another_shops_key")
        self.assertEqual(code, 0, text)
        self.assertIn("the shop refused the key", self.line(text, "A2"))
        self.assertEqual(self.copy.keyed_asked, [])
        self.assertIn("NOT RUN", self.line(text, "C1"))

    def test_an_open_shop_with_a_sign_in_box_on_its_pages_is_not_closed(self):
        self.copy.front = "<html><head><meta name='robots' content='noindex' /></head><body><input type='password' name='pwd'>Shop</body></html>"
        code, text = self.check()
        self.assertEqual(code, 0, text)
        for fine in ("A1", "A4", "A5"):
            self.assertIn("fine", self.line(text, fine))

    def test_the_live_address_in_the_copys_own_data(self):
        live = self.live.address
        self.copy.described = {1: f"<p>See <a href='{live}/product/2/'>the other hammer</a>.</p>", 2: f"<img src='{live.replace('http://', 'http://www.')}/a.png'>"}
        code, text = self.check()
        self.assertEqual(code, 0, text)
        self.assertIn("LOOK", self.line(text, "B6"))
        self.assertIn("2 of 50 products (in: description): products 1, 2", self.line(text, "B6"))
        self.assertNotIn("the other hammer", text)
        self.copy.described, self.copy.pictures_at = {}, live
        code, text = self.check()
        self.assertEqual(code, 1)
        self.assertIn("50 of 50 products have their page or their pictures at the LIVE shop's address", self.line(text, "B6"))
        code, text = self.check("--no-key", key=None)
        self.assertIn("NOT RUN", self.line(text, "B6"))

    def test_the_data_is_searched_when_the_live_shop_could_not_be_compared(self):
        self.live.challenge = True
        self.copy.described = {3: f"<a href='{self.live.address}/'>our shop</a>"}
        code, text = self.check("--sample", "2")
        self.assertIn("1 of 20 products (in: description): products 3", self.line(text, "B6"))

    def walk(self, *lines, har=False, live=True):
        """What --called says about a walk, and how often each shop was asked meanwhile."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ("walk.har" if har else "walk.txt")
            if har:
                path.write_text(json.dumps({"log": {"entries": [{"request": {"method": "GET", "url": line, "cookies": [{"value": "session-1"}]}}
                                                                 for line in lines]}}))  # fmt: skip
            else:
                path.write_text("\n".join(lines))
            before, out = (self.copy.asked, self.live.asked), io.StringIO()
            argv = ["--copy", self.copy.address, "--called", str(path)] + (["--live", self.live.address] if live else [])
            code = check_copy.run(check_copy.arguments(argv), out=out)
            self.assertEqual((self.copy.asked, self.live.asked), before)
            return code, out.getvalue()

    def test_a_walk_that_called_only_the_copy(self):
        code, text = self.walk(self.copy.address + "/", self.copy.address + "/product/1/", self.copy.address + "/wp-content/uploads/p1.png", har=True)
        self.assertEqual(code, 0, text)
        self.assertIn("3 calls were read: 3 to the copy itself, 0 to others", self.line(text, "D1"))
        for fine in ("D2", "D3", "D4"):
            self.assertIn("fine", self.line(text, fine))

    def test_a_walk_that_called_the_live_shop_and_a_counter(self):
        live, copy = self.live.address, self.copy.address
        code, text = self.walk(
            copy + "/checkout/?billing_email=ama@example.test&key=wc_order_abc",
            live + "/wp-content/uploads/a.png",
            live + "/?wc-ajax=get_refreshed_fragments",
            "https://pictures.example/" + live.split("://")[1] + "/wp-content/uploads/b.png",
            "https://www.googletagmanager.com/gtm.js?id=GTM-STANDIN",
            "https://www.google-analytics.com/g/collect?v=2&ep.email=ama@example.test",
            "https://fonts.example/css?family=Stand+In",
            "https://js.paystack.co/v2/inline.js",
            "data:image/png;base64,AAAA",
            har=True,
        )
        self.assertEqual(code, 1, text)
        self.assertIn("8 calls were read: 1 to the copy itself, 7 to others", self.line(text, "D1"))
        self.assertIn("1 pages and requests; 1 pictures; 1 through a picture service", self.line(text, "D2").replace(", ", "; "))
        self.assertIn("Google Analytics (1), Google Tag Manager (1)", self.line(text, "D3"))
        self.assertIn("how often: fonts.example (1), js.paystack.co (1)", self.line(text, "D4"))
        self.assertIn("Paystack", text)
        for never in ("ama@example.test", "wc_order_abc", "GTM-STANDIN", "session-1", "Stand+In"):
            self.assertNotIn(never, text)

    def test_a_walk_given_as_a_list_of_lines(self):
        live, copy = self.live.address, self.copy.address
        code, text = self.walk(f"GET {copy}/ 200", f"  POST {copy}/?wc-ajax=checkout 200", "", "a line without an address",
                               f"'{live.replace('http://', 'http://www.')}/wp-includes/js/jquery/jquery.min.js',")  # fmt: skip
        self.assertEqual(code, 1, text)
        self.assertIn("3 calls were read: 2 to the copy itself, 1 to others", self.line(text, "D1"))
        self.assertIn("1 scripts", self.line(text, "D2"))
        code, text = self.walk(f"GET {copy}/ 200", f"GET {live}/ 200", live=False)
        self.assertEqual(code, 0, text)
        self.assertIn("No --live address was given", self.line(text, "D2"))
        self.assertIn("LOOK", self.line(text, "D4"))
        code, text = self.walk("nothing here")
        self.assertEqual(code, 0)
        self.assertIn("NOT RUN", self.line(text, "D1"))

    def test_the_live_shops_host_outside_the_shop_is_another_host(self):
        out = io.StringIO()
        report = check_copy.Report(out)
        copy, live = check_copy.Door("https://staging.shop.example"), check_copy.Door("https://shop.example/gh")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "walk.txt"
            path.write_text("https://shop.example/about/\nhttps://staging.shop.example/gh/x.png\nhttps://shop.example/ghana/\n")
            check_copy.called(copy, live, [path], report)
        self.assertIn("No call went to the live shop", out.getvalue())
        self.assertIn("how often: shop.example (2)", out.getvalue())


if __name__ == "__main__":
    unittest.main()
