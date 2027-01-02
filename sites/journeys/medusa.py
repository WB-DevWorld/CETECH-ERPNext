"""What a shopper, the shop's staff and Paystack do at Medusa, for the journeys. Runs inside the bench container."""

import base64
import json
import re
import time
import uuid
from contextlib import contextmanager

import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, utils

ADDRESS = "http://localhost:9000"
SHOPPER = "shopper@example.test"
STAFF = {"email": "ci@example.test", "password": "ci-only-password-0001"}
PLANS_SECRET = "test-only-matlao-plans-secret-0000000001"
PICTURE = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"\7" * 64).decode()

with open("/tmp/journeys.json") as f:
    KEYS = json.load(f)
CONTROL = f"http://{KEYS['gateway']}:9933"


def call(path, method="GET", body=None, headers=None, params=None):
    answer = requests.request(method, ADDRESS + path, json=body, headers=headers, params=params, timeout=60)
    if not answer.ok:
        raise RuntimeError(f"{method} {path} was answered {answer.status_code}: {answer.text[:300]}")
    return answer.json() if answer.text else {}


def shop(path, method="GET", body=None, params=None, at="matlao", who=None):
    """What a shop asks Medusa; ``who``: for a signed-in customer (``sign_in``), else for a guest."""
    headers = {"x-publishable-api-key": KEYS[at], **({"authorization": f"Bearer {who}"} if who else {})}
    return call("/store/" + path, method, body, headers, params)


def sign_in(person, email):
    """A customer signs in at the shop, whose server signs a note for Medusa. Returns ``(token, customer's id)``;
    the first time the customer is made. ``person``: a UUID, as AccessLobby numbers people."""

    def visit():
        with open("/tmp/shop-key.pem", "rb") as f:
            key = serialization.load_pem_private_key(f.read(), password=None)
        at = int(time.time())
        head = {"alg": "ES256", "kid": "journeys-shop", "typ": "JWT"}
        says = {"iss": "journeys-shop", "aud": "medusa-customer", "sub": person, "iat": at, "exp": at + 60, "jti": str(uuid.uuid4())}
        part = lambda raw: base64.urlsafe_b64encode(raw).decode().rstrip("=")  # noqa: E731
        text = ".".join(part(json.dumps(piece).encode()) for piece in (head, says))
        r, s = utils.decode_dss_signature(key.sign(text.encode(), ec.ECDSA(hashes.SHA256())))
        note = f"{text}.{part(r.to_bytes(32, 'big') + s.to_bytes(32, 'big'))}"
        return call("/auth/customer/shop", "POST", {"note": note})["token"]

    token = visit()
    known = requests.get(ADDRESS + "/store/customers/me", headers={"x-publishable-api-key": KEYS["matlao"], "authorization": f"Bearer {token}"}, timeout=60)
    if known.status_code == 401:
        shop("customers", "POST", {"email": email, "first_name": "Ama"}, who=token)
        token = visit()
    return token, shop("customers/me", who=token)["customer"]["id"]


_signed_in = {}


def staff(path, method="GET", body=None, **params):
    if not _signed_in:
        token = call("/auth/user/emailpass", "POST", STAFF)["token"]
        _signed_in["authorization"] = "Bearer " + token
    return call("/admin/" + path, method, body, _signed_in, params)


# Goods
# -----


def variant(sku):
    found = staff("product-variants", sku=sku, fields="id,sku,product_id")["variants"]
    return found[0] if found else None


def channels(sku):
    product = staff("products", id=variant(sku)["product_id"], fields="id,*sales_channels")["products"][0]
    return {channel["name"] for channel in product["sales_channels"]}


def product(sku):
    """The product that has this code: its shops, and what the store app wrote beside it. None when there is none."""
    found = variant(sku)
    if not found:
        return None
    row = staff("products", id=found["product_id"], fields="id,status,metadata,*sales_channels")["products"][0]
    return {"shops": {channel["name"] for channel in row["sales_channels"]}, "status": row["status"], "beside": row.get("metadata") or {}}


def prices(sku):
    """One version of a product as Medusa keeps it: what the store app wrote beside it, and its prices as
    (amount, from how many, up to how many), the price of one first."""
    found = variant(sku)
    row = staff(f"products/{found['product_id']}", fields="id,*variants,*variants.prices")["product"]
    version = next(one for one in row["variants"] if one["sku"] == sku)
    steps = sorted((price.get("min_quantity") or 0, price["amount"], price.get("max_quantity")) for price in version.get("prices") or [])
    return version.get("metadata") or {}, [(amount, start or None, end) for start, amount, end in steps]


def on_offer(sku):
    """How many a shopper can still buy, all places of storage together."""
    items = staff("inventory-items", sku=sku, fields="id,sku,*location_levels")["inventory_items"]
    return sum(level["available_quantity"] for level in items[0]["location_levels"]) if items else 0


def levels(sku):
    """What Medusa keeps of these goods, all places of storage together: in stock, held for its own orders, and
    what a shopper can still buy."""
    items = staff("inventory-items", sku=sku, fields="id,sku,*location_levels")["inventory_items"]
    rows = items[0]["location_levels"] if items else []
    return tuple(sum(level[key] for level in rows) for key in ("stocked_quantity", "reserved_quantity", "available_quantity"))


def parcels(order_id):
    """How far Medusa says an order has got, and its fulfilments as Medusa keeps them."""
    found = staff(f"orders/{order_id}", fields="id,fulfillment_status,*fulfillments")["order"]
    return found["fulfillment_status"], found["fulfillments"]


# Buying
# ------


@contextmanager
def prices_put_in_by_hand(name, prices, customers):
    """What a person does in Medusa's own admin while the store app's key may not: a customer group with a price
    list for it alone, and these customers in the group. Afterwards the list and the group are gone."""
    group = staff("customer-groups", "POST", {"name": name})["customer_group"]["id"]
    lines = [{key: value for key, value in line.items() if value is not None} for line in prices]
    body = {"title": name, "description": name, "type": "override", "status": "active", "rules": {"customer.groups.id": [group]}, "prices": lines}
    kept = staff("price-lists", "POST", body)["price_list"]["id"]
    try:
        staff(f"customer-groups/{group}/customers", "POST", {"add": customers})
        yield
    finally:
        staff(f"price-lists/{kept}", "DELETE")
        staff(f"customer-groups/{group}", "DELETE")


def basket(lines, delivery="Pick up", at="matlao", who=None, seller="Consolidated"):
    """``seller``: a word of the company whose delivery choice is taken; each company at Medusa has its own."""
    region = shop("regions", at=at)["regions"][0]["id"]
    cart = shop("carts", "POST", {"region_id": region}, at=at, who=who)["cart"]
    for sku, quantity in lines:
        shop(f"carts/{cart['id']}/line-items", "POST", {"variant_id": variant(sku)["id"], "quantity": quantity}, at=at)
    address = {
        "first_name": "Ama",
        "last_name": "Test",
        "address_1": "1 Test Road",
        "city": "Accra",
        "country_code": "gh",
        "phone": "0200000000",
    }
    shop(f"carts/{cart['id']}", "POST", {"email": SHOPPER, "shipping_address": address}, at=at)
    options = shop("shipping-options", params={"cart_id": cart["id"]}, at=at)["shipping_options"]
    option = next(o for o in options if re.search(delivery, o["name"]) and seller in o["name"])
    return shop(f"carts/{cart['id']}/shipping-methods", "POST", {"option_id": option["id"]}, at=at)["cart"]


def start_payment(cart, provider, data=None, at="matlao"):
    collection = shop("payment-collections", "POST", {"cart_id": cart["id"]}, at=at)["payment_collection"]
    session = {"provider_id": provider, **({"data": data} if data else {})}
    shop(f"payment-collections/{collection['id']}/payment-sessions", "POST", session, at=at)


def order(lines, provider="pp_system_default", **how):
    """A shopper's order. With the first provider staff have already taken the money."""
    at = how.get("at", "matlao")  # the shop it is placed in: each has a key of its own
    cart = basket(lines, **how)
    start_payment(cart, provider, at=at)
    done = shop(f"carts/{cart['id']}/complete", "POST", at=at)
    if done["type"] != "order":
        raise RuntimeError(f"no order: {done}")
    if provider == "pp_system_default":
        staff(f"payments/{payment(done['order']['id'])}/capture", "POST", {})
    return done["order"]


def payment(order_id):
    found = staff(f"orders/{order_id}", fields="id,*payment_collections.payments")["order"]
    return found["payment_collections"][0]["payments"][0]["id"]


def refund(order_id, amount):
    staff(f"payments/{payment(order_id)}/refund", "POST", {"amount": amount})


# Mobile Money, sent by hand
# --------------------------


def send_mobile_money_proof(order_id, at="matlao"):
    """The shopper types the transaction's number. The proof, as staff see it, comes back."""
    shop(f"momo/{order_id}", params={"email": SHOPPER}, at=at)
    proof = {"email": SHOPPER, "transaction_id": f"T{time.time_ns() % 10**12}", "screenshot": PICTURE}
    shop(f"momo/{order_id}/proof", "POST", proof, at=at)
    return next(row for row in staff("momo", status="submitted")["momo_payments"] if row["order_id"] == order_id)


# Paystack and plans
# ------------------


def outside():
    """What the pretend Paystack was asked, and the messages Medusa sent."""
    return requests.get(CONTROL, timeout=30).json()


def paystack_says_paid(reference, times=1):
    return requests.post(CONTROL, json={"reference": reference, "times": times}, timeout=60).json()


def paid_by_paystack(lines, times=1, **how):
    """A shopper pays with Paystack, which tells Medusa so `times` times at one moment."""
    cart = basket(lines, **how)
    start_payment(cart, "pp_matlao-paystack_paystack", {"email": SHOPPER}, at=how.get("at", "matlao"))
    asked = outside()["payments"][-1]
    paystack_says_paid(asked["reference"], times)

    def orders():
        found = staff("orders", limit=10, order="-created_at", fields="id,total,payment_status,cart.id")["orders"]
        return [o for o in found if (o.get("cart") or {}).get("id") == cart["id"]]

    wait_for(lambda: any(o["payment_status"] == "captured" for o in orders()))
    return cart, asked, orders()


def messages_about(order_id):
    kept = [m for m in outside()["messages"] if m["path"] == "/hook"]
    return [m for m in kept if json.loads(m["body"]).get("order", {}).get("id") == order_id]


def pay_for_plan(invoice_id):
    """Matlao asks for a month of a plan and the member pays. The Medusa order's id comes back."""
    signed = {"authorization": "Bearer " + PLANS_SECRET}
    asked = {
        "invoice_id": invoice_id,
        "plan": "Plus",
        "interval": "monthly",
        "kind": "new",
        "amount_minor": 8000,
        "currency": "GHS",
        "email": "member@example.test",
        "name": "Test Member",
    }
    started = call("/matlao/plan-payments", "POST", asked, signed)["plan_payment"]
    paystack_says_paid(started["reference"], 2)

    def now():
        return call(f"/matlao/plan-payments/{invoice_id}", headers=signed)["plan_payment"]

    wait_for(lambda: now()["status"] == "paid" and now()["order"])
    return now()["order"]["id"]


def wait_for(done, seconds=30):
    end = time.monotonic() + seconds
    while not done():
        if time.monotonic() > end:
            raise TimeoutError("Medusa did not get there in time")
        time.sleep(0.5)
