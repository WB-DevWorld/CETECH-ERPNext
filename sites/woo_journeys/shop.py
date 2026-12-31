"""The practice WooCommerce shop of start.sh, as three kinds of people meet it.

- `api`: the shop's own staff in its admin, through WooCommerce's REST API with the practice key. It is used to
  read back what the shop really holds, and for what only shop staff do (publish a product, refund an order).
- `page`: a visitor's browser, reading a page of the storefront.
- `Shopper`: a customer who fills a basket and pays at the checkout, through the Store API that WooCommerce's
  own cart and checkout pages use.

Nothing here reaches anything but the shop on this machine.
"""

import hashlib
import hmac
import json
import re
from concurrent.futures import ThreadPoolExecutor

import requests

ADDRESS = "https://shop.woo.test"
KEYS = "/tmp/woo-key.json"
_key = []


def key():
    if not _key:
        with open(KEYS) as f:
            found = json.load(f)
        _key.append((found["key"], found["secret"]))
    return _key[0]


def api(method, path, body=None, **params):
    answer = requests.request(method, f"{ADDRESS}/wp-json/wc/v3/{path}", json=body, params=params, auth=key(), timeout=60)
    if answer.status_code >= 400:
        raise AssertionError(f"the shop answered {answer.status_code} to {method} {path}: {answer.text[:300]}")
    return answer.json()


def by_sku(sku):
    """The product or the choice the shop holds under this SKU, whatever its status, or None."""
    for status in ("any", "draft", "private"):
        found = api("GET", "products", sku=sku, status=status)
        if found:
            return found[0]
    return None


def product(number):
    return api("GET", f"products/{number}")


def variations(number):
    return api("GET", f"products/{number}/variations", per_page=50)


def publish(number):
    """What a person does in the shop's admin once the product looks right: published, and shown in the shop.

    For a product with choices that is not the whole of it: see `enable_choices`."""
    return api("PUT", f"products/{number}", {"status": "publish", "catalog_visibility": "visible"})


def enable_choices(number):
    """In the shop's admin, under Variations, a person ticks Enabled on each choice and saves.

    The store app sends each choice as a draft, and WooCommerce does not put them on sale when the main product
    is published. Until this is done the page says the product is unavailable."""
    for row in variations(number):
        if row["status"] != "publish":
            api("PUT", f"products/{number}/variations/{row['id']}", {"status": "publish"})


def order(number):
    return api("GET", f"orders/{number}")


def own_product(sku, name, price, pieces):
    """A product the shop's own staff made long ago, as the live shop's are: its SKU is the ERPNext Item's code.

    The PIM has never heard of it. Returns its number. Its pieces are counted afresh each time: the walks buy
    one at every run, and a shop with none left refuses the basket."""
    found = by_sku(sku)
    if found:
        return api("PUT", f"products/{found['id']}", {"stock_quantity": pieces})["id"]
    body = {"name": name, "sku": sku, "regular_price": str(price), "manage_stock": True, "stock_quantity": pieces, "status": "publish"}
    return api("POST", "products", body)["id"]


def delivery_choices(charge=15):
    """The shop delivers in Ghana for a flat charge, or the customer collects. Made once."""
    zones = {row["name"]: row["id"] for row in api("GET", "shipping/zones")}
    if "Ghana" in zones:
        return
    zone = api("POST", "shipping/zones", {"name": "Ghana"})["id"]
    api("PUT", f"shipping/zones/{zone}/locations", [{"code": "GH", "type": "country"}])
    flat = api("POST", f"shipping/zones/{zone}/methods", {"method_id": "flat_rate"})["instance_id"]
    api("PUT", f"shipping/zones/{zone}/methods/{flat}", {"settings": {"title": "Delivery in Ghana", "cost": str(charge), "tax_status": "none"}})
    api("POST", f"shipping/zones/{zone}/methods", {"method_id": "local_pickup"})


def as_a_gateway_leaves_it(lines, method="paystack", title="Paystack", reference="", paid=True, status=None, delivery=15):
    """An order as the shop holds it after its payment plugin has heard from the payment company.

    No payment company is asked: the practice shop has no gateway, so shop staff write the order as it would
    stand. ``lines``: [(product number, quantity)]. Returns the order."""
    person = dict(Shopper.PERSON)
    body = {
        "payment_method": method,
        "payment_method_title": title,
        "set_paid": bool(paid),
        "billing": {**person, "email": "kofi.practice@example.test"},
        "shipping": person,
        "line_items": [{"product_id": number, "quantity": quantity} for number, quantity in lines],
    }
    if reference:
        body["transaction_id"] = reference
    if status:
        body["status"] = status
    if delivery:
        body["shipping_lines"] = [{"method_id": "flat_rate", "method_title": "Delivery in Ghana", "total": f"{delivery:.2f}"}]
    return api("POST", "orders", body)


def sold_at_the_till(lines, plugin=False):
    """A sale as the shop's own till leaves it: WooCommerce's Point of Sale, the till of its phone and tablet app.

    No till is opened: shop staff write the order as the till would, paid in cash, completed, with nothing to
    deliver, and marked as made by ``pos-rest-api`` (WooCommerce's PointOfSaleOrderUtil). ``lines``: [(product
    number, quantity)]. Returns the order.

    With ``plugin``, the sale is marked as the till plugin Vitepos marks its own instead: the order's hidden
    field ``_is_vitepos`` with the value Y, beside two of its other fields (read in Vitepos 3.6.2,
    libs/class-pos-payment.php). Vitepos is not installed here, and it leaves ``created_via`` empty, where an
    order written through this door says ``rest-api``; the field is the mark either way."""
    body = {
        "payment_method": "cod",
        "payment_method_title": "Cash",
        "set_paid": True,
        "status": "completed",
        "line_items": [{"product_id": number, "quantity": quantity} for number, quantity in lines],
    }
    if plugin:
        body["meta_data"] = [{"key": "_is_vitepos", "value": "Y"}, {"key": "_vtp_outlet_id", "value": "1"}, {"key": "_vt_is_paid", "value": "Y"}]
    else:
        body["created_via"] = "pos-rest-api"
    return api("POST", "orders", body)


def hidden_field(order, name):
    """The value of one hidden field of an order as the shop gives it (``meta_data``), or None."""
    found = None
    for field in order.get("meta_data") or []:
        if field.get("key") == name:
            found = field.get("value")
    return found


def send_messages_to(address, secret):
    """Shop staff add the webhooks under WooCommerce > Settings > Advanced, as docs/INCOMING_LIST.md says."""
    there = {row["topic"] for row in api("GET", "webhooks", per_page=50) if row["delivery_url"] == address and row["status"] == "active"}
    for topic in ("order.created", "order.updated", "order.restored"):
        if topic not in there:
            api("POST", "webhooks", {"name": f"ERPNext: {topic}", "topic": topic, "delivery_url": address, "secret": secret, "status": "active"})


def run_queue():
    """The shop's background queue, which a real shop's visitors keep moving (practice-only.php). Returns how many jobs ran."""
    answer = requests.get(f"{ADDRESS}/wp-admin/admin-ajax.php", params={"action": "practice_run_queue"}, timeout=120)
    return int(answer.text.strip() or 0) if answer.text.strip().isdigit() else answer.text[:200]


def stop_messages():
    for row in api("GET", "webhooks", per_page=50):
        if row["status"] == "active":
            api("PUT", f"webhooks/{row['id']}", {"status": "paused"})


def set_status(number, status):
    return api("PUT", f"orders/{number}", {"status": status})


def payment_method(code, title, on=True):
    """Shop staff switch one of WooCommerce's own payment methods on or off, under the name customers see."""
    return api("PUT", f"payment_gateways/{code}", {"enabled": bool(on), "title": title})


def money_seen(number, reference=""):
    """The shop's staff have seen an order's money and say so on their payment method's own page, which tells
    WooCommerce that the payment is complete (practice-only.php). ``reference``: what the shop keeps for the money."""
    answer = requests.post(
        f"{ADDRESS}/wp-json/wc-practice/v1/money-seen", json={"order": number, "reference": reference}, auth=key(), timeout=60
    )
    if answer.status_code >= 400:
        raise AssertionError(f"the practice shop would not complete the payment: {answer.status_code} {answer.text[:200]}")
    return answer.json()


# Paystack's own plugin, when the practice shop has it (paystack.zip). Paystack is never asked: practice-only.php
# answers the plugin in its place, from what is said here. Keys of no account, put together so that no scanner
# takes them for real ones.
PAYSTACK_KEY = "_".join(("sk", "test", "practice" * 4))
PAYSTACK_PUBLIC = "_".join(("pk", "test", "practice" * 4))


def paystack():
    """Shop staff switch Paystack on in its test mode, with the customer sent to Paystack's own page. Returns
    whether the plugin is there."""
    if not any(row["id"] == "paystack" for row in api("GET", "payment_gateways")):
        return False
    settings = {"testmode": "yes", "test_secret_key": PAYSTACK_KEY, "test_public_key": PAYSTACK_PUBLIC, "payment_page": "redirect"}
    api("PUT", "payment_gateways/paystack", {"enabled": True, "settings": settings})
    return True


def payment_opened(number):
    """The reference the plugin gave this order's newest payment at Paystack."""
    return hidden_field(order(number), "_paystack_txn_ref")


def notes(number):
    """The notes on an order, the newest first."""
    return [row["note"] for row in api("GET", f"orders/{number}/notes")]


def pay_again(number, method="paystack"):
    """The customer whose payment failed opens the order's own pay page, from the shop's mail or their account,
    and pays once more. Returns the status of the answer and where the shop sends them."""
    held = order(number)
    visit = requests.Session()
    visit.headers["User-Agent"] = "Mozilla/5.0 practice visitor"
    where = held["payment_url"]
    html = visit.get(where, timeout=60).text
    nonce = re.search(r'name="woocommerce-pay-nonce"[^>]*value="([^"]+)"', html)
    if not nonce:
        raise AssertionError(f"the shop shows no pay page for order {number} ({held['status']})")
    form = {"payment_method": method, "woocommerce_pay": "1", "woocommerce-pay-nonce": nonce.group(1), "terms": "1", "terms-field": "1"}
    answer = visit.post(where, data=form, timeout=60, allow_redirects=False)
    return answer.status_code, answer.headers.get("Location", "")


def at_paystack(reference, **what):
    """What Paystack holds of a payment from now on: `status`, `amount` (in pesewas), `currency`. With `together`, all
    who ask in the next so many seconds get their answer at the same moment."""
    answer = requests.post(f"{ADDRESS}/wp-json/wc-practice/v1/paystack", json={"reference": reference, **what}, auth=key(), timeout=60)
    if answer.status_code >= 400:
        raise AssertionError(f"the practice shop knows no such payment: {answer.status_code} {answer.text[:200]}")
    return answer.json()


def customer_comes_back(reference):
    """Paystack sends the customer's browser back to the shop after the payment. Returns where the shop leads them."""
    answer = requests.get(f"{ADDRESS}/wc-api/WC_Gateway_Paystack/", params={"reference": reference}, timeout=60, allow_redirects=False)
    return answer.status_code, answer.headers.get("Location", "")


def paystack_tells(reference, key_used=PAYSTACK_KEY):
    """Paystack's own signed message "this payment succeeded", to the address its plugin gives. Returns the shop's answer."""
    body = json.dumps({"event": "charge.success", "data": {"reference": reference, "domain": "test"}}).encode()
    signature = hmac.new(key_used.encode(), body, hashlib.sha512).hexdigest()
    headers = {"X-Paystack-Signature": signature, "Content-Type": "application/json"}
    return requests.post(f"{ADDRESS}/wc-api/Tbz_WC_Paystack_Webhook/", data=body, headers=headers, timeout=60).status_code


def one_payment_at_a_time():
    """Whether the store app's helper of that name is on the practice shop (start.sh puts it there, when the store app has it)."""
    return requests.get(f"{ADDRESS}/wp-json/wc-practice/v1/paystack", auth=key(), timeout=60).json()["one_at_a_time"]


def both_at_once(reference):
    """The customer comes back in the very second in which Paystack's message comes in. Both ask Paystack about the
    payment, and practice-only.php holds back both answers until the same moment. Returns the shop's two answers."""
    at_paystack(reference, status="success", together=2)
    with ThreadPoolExecutor(2) as two:
        told, back = two.submit(paystack_tells, reference), two.submit(customer_comes_back, reference)
        return told.result(), back.result()[0]


def refund(number, amount, why="Practice refund"):
    """Shop staff refund part of an order by hand (no payment company is asked)."""
    return api("POST", f"orders/{number}/refunds", {"amount": f"{amount:.2f}", "reason": why, "api_refund": False})


def down(seconds):
    """The practice shop answers 503 on its WooCommerce API for this many seconds (practice-only.php)."""
    answer = requests.post(f"{ADDRESS}/wp-json/wc-practice/v1/down", json={"seconds": seconds}, auth=key(), timeout=60)
    if answer.status_code >= 400:
        raise AssertionError(f"the practice shop would not go down: {answer.status_code} {answer.text[:200]}")


def page(path):
    """A page of the storefront, as a visitor who is not signed in gets it: (status, html)."""
    answer = requests.get(f"{ADDRESS}/{path.lstrip('/')}", timeout=60, headers={"User-Agent": "Mozilla/5.0 practice visitor"})
    return answer.status_code, answer.text


def shown_price(html):
    """The first price a product page shows, as a number, or None."""
    found = re.search(r'<p class="price">.*?<bdi>(.*?)</bdi>', html, re.S)
    if not found:
        return None
    digits = re.sub(r"<[^>]+>|&[a-z0-9#]+;|[^0-9.]", "", found.group(1))
    return float(digits) if digits else None


class Shopper:
    """One customer's visit: a basket of their own, then the checkout."""

    PERSON = {
        "first_name": "Ama",
        "last_name": "Practice",
        "address_1": "12 Practice Road",
        "address_2": "",
        "city": "Accra",
        "state": "AA",
        "postcode": "",
        "country": "GH",
        "phone": "0200000001",
    }

    def __init__(self, email="ama.practice@example.test"):
        self.email = email
        self.session = requests.Session()
        self.headers = {}
        self._ask("GET", "cart")

    def _ask(self, method, path, body=None):
        answer = self.session.request(
            method, f"{ADDRESS}/wp-json/wc/store/v1/{path}", json=body, headers=self.headers, timeout=60
        )
        for name in ("Nonce", "Cart-Token"):
            if answer.headers.get(name):
                self.headers[name] = answer.headers[name]
        self.status = answer.status_code
        try:
            return answer.json()
        except ValueError:
            return {"message": answer.text[:300]}

    def add(self, number, quantity=1, variation=None):
        """Put a product in the basket. Returns the shop's answer; `self.status` is 201 when it went in."""
        body = {"id": number, "quantity": quantity}
        if variation:
            body["variation"] = variation
        return self._ask("POST", "cart/add-item", body)

    def set_quantity(self, cart, sku, quantity):
        line = next(row for row in cart["items"] if row["sku"] == sku)
        return self._ask("POST", "cart/update-item", {"key": line["key"], "quantity": quantity})

    def cart(self):
        return self._ask("GET", "cart")

    def deliver_to_me(self):
        return self._ask("POST", "cart/update-customer", {"shipping_address": self.PERSON, "billing_address": {**self.PERSON, "email": self.email}})

    def choose_delivery(self, cart, method):
        """Choose one of the delivery choices the shop offers, by the start of its id ("flat_rate", "local_pickup")."""
        package = cart["shipping_rates"][0]
        rate = next(row for row in package["shipping_rates"] if row["rate_id"].startswith(method))
        return self._ask("POST", "cart/select-shipping-rate", {"package_id": package["package_id"], "rate_id": rate["rate_id"]})

    def pay(self, method="cod", note=""):
        """Place the order. Returns the shop's answer: `order_id` and `status` when it was taken."""
        body = {
            "billing_address": {**self.PERSON, "email": self.email},
            "shipping_address": self.PERSON,
            "payment_method": method,
            "customer_note": note,
        }
        return self._ask("POST", "checkout", body)
