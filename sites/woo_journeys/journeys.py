"""Whole pieces of business at a WooCommerce shop, from the PIM to the shopper and back to the books.

From the bench's `sites` folder, on the practice site of start.sh:

    ../env/bin/python journeys.py <site> [name of a journey ...]

The shop is a real WordPress with WooCommerce on this machine. Each journey says what it saw, line by line, and
the run ends with 1 when a line is not as it should be. Where the app offers staff a button, the function
behind it is called, as the login whose work it is. The timed work is called here too, because the practice
bench has no scheduler. Refused: a site without `allow_tests`.
"""

import io
import json
import sys
import time
import traceback
from contextlib import contextmanager

import frappe
import requests
import shop
from frappe.utils import flt
from prepare import CHANNEL, GOODS, OWNER, PAINT, PRICES, STORE, SURFACE, WAREHOUSE, login

CONNECTION = "Bridge Store Connection"
CHANGE = "Bridge Outgoing Change"
ORDER = "Bridge Store Order"
PROFILE = "PIM WooCommerce Publication Profile"
PERSON = "Needs a Person"
JOURNEYS = {}
results = []


def journey(function):
    JOURNEYS[function.__name__] = function
    return function


def check(right, what, seen=""):
    results.append((bool(right), what))
    print(("  ok    " if right else "  FAIL  ") + what + (f"   [{seen}]" if seen != "" else ""), flush=True)
    return right


def on_a_new_system(new, right, what, seen=""):
    """A check of how something first arrives. On a system the journeys have run on before, it is named and not counted."""
    if new:
        return check(right, what, seen)
    print(f"  --    {what}   [only on a new system; this one has been walked before]", flush=True)
    return True


# What the scheduler and the staff do
# -----------------------------------


def keep():
    frappe.db.commit()
    frappe.local.message_log = []


@contextmanager
def as_user(name):
    frappe.set_user(login(name))
    try:
        yield
    finally:
        frappe.set_user("Administrator")


def send(rounds=20):
    """The send list's round, as the scheduler runs it every minute."""
    from cetech_commerce_bridge.sending import worker

    for _ in range(rounds):
        done = worker.process_due()
        keep()
        if not done:
            return


def switch(**boxes):
    """A System Manager ticks or unticks boxes on the shop's connection."""
    with as_user("system"):
        connection = frappe.get_doc(CONNECTION, STORE)
        connection.update(boxes)
        connection.save()
    keep()


def send_stock():
    from cetech_commerce_bridge.woocommerce import stock

    stock.queue_stock(STORE)
    keep()
    send()


def send_prices():
    from cetech_commerce_bridge.woocommerce import prices

    prices.queue_prices(STORE)
    keep()
    send()


def read_orders():
    from cetech_commerce_bridge.woocommerce import orders

    counts = orders.read_and_make(STORE)
    keep()
    return counts


def changes(**filters):
    return frappe.get_all(
        CHANGE,
        filters={"external_instance": STORE, **filters},
        fields=["name", "operation", "status", "held_for", "title", "external_reference", "last_error_code", "last_error"],
        order_by="creation",
    )


def store_order(number):
    return frappe.get_doc(ORDER, f"{STORE}-o-{number}")


def shelf(code):
    return flt(frappe.db.get_value("Bin", {"item_code": code, "warehouse": WAREHOUSE}, "actual_qty"))


def may_be_sold(code):
    """What the store app tells the shop: the shelf, less what submitted Sales Orders reserve and what web
    orders hold that ERPNext has not booked yet. On a new system that is simply the shelf. That the open
    orders are counted rightly is seen from outside in the journeys of the guest and of the delivery."""
    from cetech_commerce_bridge.woocommerce import stock

    return stock.may_be_sold(code, [WAREHOUSE])


def receive(code, quantity, cost=10):
    line = {"item_code": code, "qty": quantity, "t_warehouse": WAREHOUSE, "basic_rate": cost}
    frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Receipt", "company": OWNER, "items": [line]}).submit()
    keep()


def set_price(code, amount):
    """Whoever keeps the prices changes one in ERPNext's price list."""
    with as_user("prices"):
        row = frappe.get_doc("Item Price", {"item_code": code, "price_list": PRICES})
        if flt(row.price_list_rate) != flt(amount):
            row.price_list_rate = amount
            row.save()
    keep()


def picture_bytes(colour):
    from PIL import Image

    out = io.BytesIO()
    Image.new("RGB", (640, 640), colour).save(out, "JPEG")
    return out.getvalue()


# The PIM, by the hands a product goes through
# --------------------------------------------


def product_in_the_pim(title, family, category, versions, words="A practice product.", details=None, **more):
    """One product through the PIM: an editor writes it, a reviewer and a manager pass it, and it is made ready.

    ``versions``: {ERPNext Item: {attribute: value}}. Returns the product's name in the PIM."""
    from cetech_pim.services import simple
    from cetech_pim.tests import factories as pim

    with as_user("editor"):
        name = simple.add_product(title, family)["name"]
        simple.save(
            name,
            {
                "product": {"primary_category": category, "no_manufacturer_model": 1},
                "text": {"short_description": words, "long_description": f"{words}\nLine two of the long text.", **more},
                "details": details or {"w_material": "Steel"},
            },
        )
    code = frappe.scrub(title)[:40]
    file = pim.make_private_file(f"{code}.jpg", content=picture_bytes((200, 60, 40)))
    picture = pim.make_media_asset(code, title, file=file.name)
    pim.make_product_media(name, picture.name, "primary_image")
    with as_user("editor"):
        rows = [{"values": values, "erp_item": item, "label": " ".join(values.values())} for item, values in versions.items()]
        failed = simple.add_versions(name, rows, "1 piece")["failed"]
        simple.set_place(name, SURFACE, 1)
        problems = [failed, simple.product(name)["left"], simple.send_for_check(name)["problems"]]
    with as_user("reviewer"):
        problems.append(simple.pass_product(name)["problems"])
    with as_user("manager"):
        problems.append(simple.pass_product(name)["problems"])
        problems.append(simple.make_ready_for_shops(name)["problems"])
    keep()
    if any(problems):
        raise AssertionError(f"{title} did not get through the PIM: {problems}")
    return name


def through_the_checks(name):
    """From wherever the product stands: sent for check, passed by a reviewer and a manager, made ready. Returns the problems."""
    from cetech_pim.services import simple

    problems = []
    for state, who, step in (
        ("Enrichment", "editor", simple.send_for_check),
        ("Ready for Review", "reviewer", simple.pass_product),
        ("Reviewed", "manager", simple.pass_product),
    ):
        if frappe.db.get_value("PIM Product Model", name, "editorial_state") == state:
            with as_user(who):
                problems.append(step(name)["problems"])
            keep()
    with as_user("manager"):
        problems.append(simple.make_ready_for_shops(name)["problems"])
    keep()
    return [problem for problem in problems if problem]


def listings_of(name):
    return frappe.get_all(
        "PIM Listing", filters={"product_model": name, "sales_surface": SURFACE, "editorial_state": "Approved"}, pluck="name", order_by="creation"
    )


def store_plan(name, topology):
    """A PIM Manager makes the product's store plan for the shop: one product, or one with choices."""
    with as_user("manager"):
        profile = frappe.get_doc(
            {
                "doctype": PROFILE,
                "external_instance": STORE,
                "sales_surface": SURFACE,
                "product_model": name,
                "locale": "en-GH",
                "topology": topology,
                "participating_listings": [{"listing": listing} for listing in listings_of(name)],
            }
        ).insert()
    keep()
    return profile.name


def to_the_shop(profile):
    """A PIM Manager presses Send missing categories, then Send to the store; the send list's rounds follow."""
    from cetech_commerce_bridge.woocommerce.publishing import send_missing_categories, send_to_store

    with as_user("manager"):
        categories = send_missing_categories(profile)
    keep()
    send()
    with as_user("manager"):
        answer = send_to_store(profile)
    keep()
    send()
    return categories, answer


def number_at_shop(doctype, name, entity="product"):
    return frappe.db.get_value(
        "PIM External Entity Mapping",
        {"external_instance": STORE, "internal_doctype": doctype, "internal_name": name, "external_entity_type": entity},
        "external_id",
    )


def hammer():
    """The one-version product of these journeys, made once and found again."""
    name = frappe.db.get_value("PIM Product Model", {"product_name": "Practice hammer"}, "name")
    if name:
        return name, frappe.db.get_value(PROFILE, {"product_model": name}, "name")
    name = product_in_the_pim("Practice hammer", "w_tool", "w_tools", {"W-HAMMER": {}}, "A hammer for the practice shop.")
    return name, store_plan(name, "Simple")


def read_messages(rounds=10):
    """The incoming list's round, as the scheduler runs it every minute."""
    from cetech_commerce_bridge.receiving import worker

    for _ in range(rounds):
        done = worker.process_due()
        keep()
        if not done:
            return


def drafts_for(number):
    """Every Sales Order made for this order of the shop, cancelled ones too."""
    return frappe.get_all("Sales Order", filters={"po_no": f"Store order {number}"}, pluck="name")


def enough(code, pieces=10):
    """The journeys leave orders open, as real days do, and each holds goods. More are received when few are free."""
    if may_be_sold(code) < pieces:
        receive(code, 2 * pieces, 20)


def hammer_at_shop():
    """The hammer's number at the shop, published, with its price and stock there."""
    name, profile = hammer()
    if not number_at_shop("PIM Product Model", name):
        switch(sending_allowed=1)
        to_the_shop(profile)
    number = int(number_at_shop("PIM Product Model", name))
    switch(sending_allowed=1, send_prices=1, send_stock=1)
    enough("W-HAMMER")
    send_prices()
    send_stock()
    if shop.product(number)["status"] != "publish":
        shop.publish(number)
    return number


def buy(lines, delivery="flat_rate", note="", method="cod"):
    """A guest fills a basket and chooses a way to pay at the checkout: cash on delivery, unless another is
    named. ``lines``: [(number, quantity)]."""
    shop.delivery_choices()
    shopper = shop.Shopper()
    for number, quantity in lines:
        answer = shopper.add(number, quantity)
        if shopper.status != 201:
            raise AssertionError(f"the basket refused product {number}: {answer}")
    shopper.deliver_to_me()
    shopper.choose_delivery(shopper.cart(), delivery)
    answer = shopper.pay(method, note)
    if not answer.get("order_id"):
        raise AssertionError(f"the checkout refused the order: {answer}")
    return answer["order_id"]


def sales_order_of(number):
    name = frappe.db.get_value(ORDER, f"{STORE}-o-{number}", "sales_order")
    return frappe.get_doc("Sales Order", name) if name else None


def deliver(sales_order):
    """Sales staff submit the draft; stock staff make and submit its Delivery Note. Returns the Delivery Note."""
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    with as_user("salesperson"):
        frappe.get_doc("Sales Order", sales_order).submit()
    keep()
    with as_user("storekeeper"):
        note = make_delivery_note(sales_order)
        note.insert()
        note.submit()
    keep()
    return note


# The journeys
# ------------


@journey
def the_shop_is_connected_and_nothing_is_sent_until_allowed():
    """The key is tried, and the three locks hold a change until a System Manager opens the last one."""
    from cetech_commerce_bridge.woocommerce.connection import test_connection

    new = shop.api("GET", "products/categories", search="Practice") == []
    price = GOODS["W-HAMMER"][0]
    if not new:
        hammer_at_shop()  # with its price there, so that a change of price can be held back below
    switch(sending_allowed=0)
    with as_user("system"):
        answer = test_connection(STORE)
    keep()
    connection = frappe.get_doc(CONNECTION, STORE)
    check(answer == "Works", "Test the connection reads the real shop with its key", answer)
    check(connection.store_version and connection.store_currency == "GHS", "It notes the shop's WooCommerce version and its main currency", f"{connection.store_version}, {connection.store_currency}")
    name, profile = hammer()
    from cetech_commerce_bridge.woocommerce.publishing import send_missing_categories

    if new:
        # The first thing ever sent to this shop: the product's two categories.
        with as_user("manager"):
            send_missing_categories(profile)
        keep()
        send()
    else:
        # The shop has the categories and the product by now: a new price is what is held back.
        set_price("W-HAMMER", price + 1)
        send_prices()
    waiting = [row for row in changes(status="Waiting") if row.held_for]
    check(waiting and all(row.held_for == "Sending Not Allowed for This Store" for row in waiting), "With Sending to This Store Is Allowed unticked, the changes wait and say why", {row.held_for for row in waiting})
    if new:
        check(shop.api("GET", "products/categories", search="Practice") == [], "The shop has received nothing")
    else:
        check(flt(shop.product(number_at_shop("PIM Product Model", name))["regular_price"]) == price, "The shop has received nothing: its price is the old one")
    with as_user("manager"):
        refused = False
        try:
            connection = frappe.get_doc(CONNECTION, STORE)
            connection.sending_allowed = 1
            connection.save()
        except frappe.PermissionError:
            refused = True
        frappe.db.rollback()
    check(refused, "A PIM Manager may not allow sending: that is a System Manager's tick")
    switch(sending_allowed=1)
    send()
    left = changes(status=("not in", ("Sent", "Replaced")))
    if new:
        check(not left and len(shop.api("GET", "products/categories", search="Practice")) == 2, "Once a System Manager ticks it, the waiting changes go by themselves, and the shop has both categories", [(row.title, row.status, row.held_for, row.last_error) for row in left])
    else:
        check(not left and flt(shop.product(number_at_shop("PIM Product Model", name))["regular_price"]) == price + 1, "Once a System Manager ticks it, the waiting change goes by itself, and the shop has the new price", [(row.title, row.status, row.held_for, row.last_error) for row in left])
        set_price("W-HAMMER", price)
        send_prices()


@journey
def a_product_from_the_pim_reaches_the_shop():
    """Test 1 and 2: made in the PIM, sent as a hidden draft, read back, and never made twice."""
    switch(sending_allowed=1)
    name, profile = hammer()
    categories, answer = to_the_shop(profile)
    listing = listings_of(name)[0]
    number = number_at_shop("PIM Product Model", name) or number_at_shop("PIM Listing", listing)
    check(number, "The PIM keeps the number the shop gave the product", number)
    if not number:
        print("       send list:", [(row.operation, row.status, row.held_for, row.last_error_code, row.last_error) for row in changes()])
        return
    at_shop = shop.product(number)
    code = frappe.db.get_value("PIM SKU", {"erp_item": "W-HAMMER"}, "sku_code")
    check(at_shop["name"] == "Practice hammer" and at_shop["sku"] == code, "The shop holds it under its name, with the PIM's code for the stock item as SKU", f"{at_shop['name']}, {at_shop['sku']}")
    new = at_shop["status"] == "draft"
    on_a_new_system(new, (at_shop["status"], at_shop["catalog_visibility"]) == ("draft", "hidden"), "It arrives as a hidden draft: no customer sees it before a person publishes it", f"{at_shop['status']}, {at_shop['catalog_visibility']}")
    check("ammer" in at_shop["short_description"] and "Line two" in at_shop["description"], "Its short and long descriptions are the PIM's")
    names = [row["name"] for row in at_shop["categories"]]
    parents = shop.api("GET", "products/categories", search="Practice")
    under = {row["name"]: row["parent"] for row in parents}
    check("Practice tools" in names and under.get("Practice tools") and under.get("Practice hardware") == 0, "Its category was made at the shop under its parent category, and the product stands in it", f"{names}, {under}")
    details = {row["name"]: row["options"] for row in at_shop["attributes"]}
    check(details.get("Material") == ["Steel"], "Its details go as attributes a customer can read", details)
    pictures = at_shop["images"]
    check(len(pictures) == 1 and pictures[0]["src"].startswith(shop.ADDRESS), "The shop fetched its picture through the short-lived link and keeps its own copy", [row["src"][-40:] for row in pictures])
    on_a_new_system(new, at_shop["regular_price"] == "" and at_shop["stock_quantity"] is None, "No price and no stock figure went with the product: they are sent on their own", f"{at_shop['regular_price']!r}, {at_shop['stock_quantity']}")
    status, _html = shop.page(f"?p={number}")
    on_a_new_system(new, status == 404, "A visitor who guesses its address gets Not Found while it is a draft", status)
    before = len(changes())
    from cetech_commerce_bridge.woocommerce.publishing import send_to_store

    with as_user("manager"):
        again = send_to_store(profile)
    keep()
    send()
    same = shop.api("GET", "products", sku=code, status="any")
    check(len(same) == 1 and same[0]["id"] == int(number), "Pressing Send to the store again makes no second product at the shop", f"listed {again['listed']}, already {again['already']}, products with the SKU {len(same)}")
    with as_user("manager"):
        third = send_to_store(profile)
    keep()
    send()
    check(third["listed"] == 0 and len(changes()) == before + again["listed"], "A third press, with nothing changed, lists nothing at all", f"listed {third['listed']}, already {third['already']}")
    check(len(shop.product(number)["images"]) == 1 and len(shop.api("GET", "products", sku=code, status="any")) == 1, "The shop still has one product with one picture")
    log = frappe.get_all("PIM Sync Log", filters={"external_instance": STORE, "external_id": str(number)}, fields=["event_type", "status"])
    check(any(row.status == "Succeeded" for row in log), "The PIM's Sync Log has the line Sent to Store", log)
    left = changes(status=("not in", ("Sent", "Replaced")))
    check(not left, "Nothing is left on the send list for a person", [(row.title, row.operation, row.status, row.held_for, row.last_error) for row in left])


@journey
def prices_and_stock_follow_erpnext():
    """Tests 4 and 5: the price list's price and what may be sold reach the shop, and follow a change."""
    name, profile = hammer()
    number = number_at_shop("PIM Product Model", name)
    if not number:
        a_product_from_the_pim_reaches_the_shop()
        number = number_at_shop("PIM Product Model", name)
    new = shop.product(number)["status"] == "draft"
    switch(send_prices=1, send_stock=1)
    price, _cost, pieces = GOODS["W-HAMMER"]
    set_price("W-HAMMER", price)
    send_prices()
    send_stock()
    at_shop = shop.product(number)
    check(flt(at_shop["regular_price"]) == price, "The shop shows the price of the price list, tax included", at_shop["regular_price"])
    on_a_new_system(new, at_shop["stock_quantity"] == shelf("W-HAMMER") == pieces, "On a new system the shop shows all that ERPNext holds on the shop's shelf", f"{at_shop['stock_quantity']} of {shelf('W-HAMMER')}")
    check(at_shop["manage_stock"] is True and at_shop["stock_quantity"] == may_be_sold("W-HAMMER"), "The shop shows what may be sold: the shelf, less what orders already hold", f"{at_shop['stock_quantity']}, shelf {shelf('W-HAMMER')}")
    set_price("W-HAMMER", price + 5)
    send_prices()
    check(flt(shop.product(number)["regular_price"]) == price + 5, "A price changed in ERPNext is the shop's price after the next round", shop.product(number)["regular_price"])
    set_price("W-HAMMER", price)
    send_prices()
    at_shop_before = shop.product(number)["stock_quantity"]
    receive("W-HAMMER", 5, 20)
    from cetech_commerce_bridge.woocommerce import stock

    stock.queue_changed_items()  # the round of every minute, which takes only the Items that moved
    keep()
    send()
    check(shop.product(number)["stock_quantity"] == at_shop_before + 5 == may_be_sold("W-HAMMER"), "Five pieces received in ERPNext raise the shop's figure by five within the minute's round", f"{at_shop_before} to {shop.product(number)['stock_quantity']}")
    before = len(changes())
    send_prices()
    send_stock()
    check(len(changes()) == before, "A round in which nothing changed sends nothing")
    on_a_new_system(new, shop.product(number)["status"] == "draft", "Price and stock did not publish the product: it is still a draft", shop.product(number)["status"])


@journey
def a_person_publishes_it_and_a_visitor_sees_it():
    """The product page as a customer gets it: name, price, in stock, and the button to buy."""
    name, _profile = hammer()
    number = number_at_shop("PIM Product Model", name)
    shop.publish(number)
    at_shop = shop.product(number)
    status, html = shop.page(at_shop["permalink"].replace(shop.ADDRESS, ""))
    check(status == 200 and "Practice hammer" in html, "Once shop staff publish it, its page opens for a visitor", status)
    check(shop.shown_price(html) == flt(at_shop["price"]), "The page shows the price ERPNext sent", shop.shown_price(html))
    check("single_add_to_cart_button" in html and "in-stock" in html, "It can be put in the basket, and says it is in stock")
    check("Steel" in html and "wp-content/uploads" in html, "The page shows its details and its picture")


@journey
def a_change_in_the_pim_reaches_the_shop():
    """Test 3: new words, approved again, reach the product the shop already has. Nothing else of it moves."""
    from cetech_commerce_bridge.woocommerce.publishing import send_to_store
    from cetech_pim.services import simple

    number = hammer_at_shop()
    name, profile = hammer()
    through_the_checks(name)  # an earlier run may have stopped half way
    before = shop.product(number)
    words = f"A hammer with a new line, written at {frappe.utils.now()[11:19]}."
    with as_user("manager"):
        simple.make_changes(name)  # only a PIM Manager may open an approved product again
    with as_user("editor"):
        simple.save(name, {"text": {"short_description": words}})
    keep()
    refused = ""
    with as_user("manager"):
        try:
            send_to_store(profile)
        except frappe.ValidationError as exc:
            refused = str(exc)
            frappe.db.rollback()
    keep()
    send()
    check(refused and words not in shop.product(number)["short_description"], "Words that nobody has approved yet are refused when somebody presses Send to the store, and the shop keeps the old ones", refused[:160])
    problems = through_the_checks(name)
    with as_user("manager"):
        answer = send_to_store(profile)
    keep()
    send()
    after = shop.product(number)
    check(not problems, "The changed product goes through check, approval and Make ready again", problems)
    check(words in after["short_description"], "The shop's product has the new words", f"listed {answer.get('listed')}")
    same = ("id", "status", "catalog_visibility", "regular_price", "stock_quantity", "sku", "slug")
    check(all(after[key] == before[key] for key in same), "It is the same product: still published, its price, stock, SKU and address as before", {key: after[key] for key in same})
    check(len(after["images"]) == len(before["images"]) and len(shop.api("GET", "products", sku=after["sku"], status="any")) == 1, "No second product and no second picture")
    left = changes(status=("not in", ("Sent", "Replaced")))
    check(not left, "Nothing is left on the send list", [(row.title, row.status, row.held_for, row.last_error) for row in left])


@journey
def a_product_with_colours():
    """Test 6: one product with two colours, each its own stock item, price and stock, and a shopper's choice."""
    switch(sending_allowed=1, send_prices=1, send_stock=1, read_orders_hourly=1)
    name = frappe.db.get_value("PIM Product Model", {"product_name": "Practice paint"}, "name")
    new = not name
    if not name:
        versions = {code: {"w_colour": colour} for code, (colour, _price, _cost, _pieces) in PAINT.items()}
        name = product_in_the_pim("Practice paint", "w_paint", "w_paints", versions, "Paint for the practice shop.")
    profile = frappe.db.get_value(PROFILE, {"product_model": name}, "name") or store_plan(name, "Variable")
    if not new:
        enough("W-PAINT-BLUE", 2)
    to_the_shop(profile)
    number = number_at_shop("PIM Product Model", name)
    check(number, "The PIM keeps the shop's number for the main product", number)
    if not number:
        print("       send list:", [(row.operation, row.status, row.held_for, row.last_error_code, row.last_error) for row in changes(status=("!=", "Sent"))])
        return
    send_prices()
    send_stock()
    main_product, choices = shop.product(number), shop.variations(number)
    check(main_product["type"] == "variable" and (main_product["status"] == "draft" or not new), "The shop holds one product with choices; it arrived as a draft", f"{main_product['type']}, {main_product['status']}")
    colours = {row["name"]: row["options"] for row in main_product["attributes"] if row["variation"]}
    check(colours == {"Colour": ["Red", "Blue"]} or colours == {"Colour": ["Blue", "Red"]}, "Colour is the choice a customer makes, with both colours", colours)
    by_colour = {row["attributes"][0]["option"]: row for row in choices if row["attributes"]}
    codes = {colour: frappe.db.get_value("PIM SKU", {"erp_item": item}, "sku_code") for item, (colour, *_rest) in PAINT.items()}
    check(len(choices) == 2 and {colour: row["sku"] for colour, row in by_colour.items()} == codes, "Each colour is a choice of its own with its own SKU", {colour: row["sku"] for colour, row in by_colour.items()})
    right = all(
        flt(by_colour[colour]["regular_price"]) == price
        # On a later run some pieces are in web orders that ERPNext has not booked yet, and the shop is told less.
        and (by_colour[colour]["stock_quantity"] == shelf(item) if new else 0 <= by_colour[colour]["stock_quantity"] <= shelf(item))
        for item, (colour, price, _cost, _pieces) in PAINT.items()
        if colour in by_colour
    )
    check(right and len(by_colour) == 2, "Each colour has its own price and its own stock from ERPNext", {colour: (row["regular_price"], row["stock_quantity"]) for colour, row in by_colour.items()})
    before = len(shop.variations(number))
    to_the_shop(profile)
    check(len(shop.variations(number)) == before, "Sending it again makes no third colour")
    shop.publish(number)
    address = shop.product(number)["permalink"].replace(shop.ADDRESS, "")
    status, html = shop.page(address)
    if any(row["status"] != "publish" for row in shop.variations(number)):
        check(status == 200 and "currently out of stock and unavailable" in html, "Publishing the main product is not enough: its page says it is unavailable, because each colour arrived as a draft of its own", status)
        shop.enable_choices(number)
        status, html = shop.page(address)
    check(status == 200 and "variations_form" in html and "Blue" in html and "Red" in html, "With Enabled ticked on each colour, its page lets a visitor choose the colour", status)
    to_the_shop(profile)
    send_prices()
    check({row["status"] for row in shop.variations(number)} == {"publish"} and shop.product(number)["status"] == "publish", "A later sending leaves the product and its colours on sale")
    blue = by_colour.get("Blue")
    if not blue:
        return
    order_number = buy([(blue["id"], 1)])
    read_orders()
    made = sales_order_of(order_number)
    lines = [(row.item_code, row.qty, flt(row.rate)) for row in made.items] if made else []
    check(lines == [("W-PAINT-BLUE", 1, PAINT["W-PAINT-BLUE"][1])], "A guest buys the blue one, and the draft Sales Order asks for the blue stock item at its price", lines)


@journey
def a_products_details_fill_the_shops_own_sections():
    """What the PIM knows of a product of a ready-made kind, in the sections of the shop's page (CETECH Product Details)."""
    from cetech_pim.services import product_kinds

    if "cetech_details" not in (shop.api("GET", "products", per_page=1) or [{}])[0]:
        print("  --   the shop does not have the plugin CETECH Product Details, so there is nothing to walk")
        return
    switch(sending_allowed=1, send_product_details=1)
    title = "Practice chisel"
    name = frappe.db.get_value("PIM Product Model", {"product_name": title}, "name")
    if not name:
        if not frappe.db.exists("PIM Product Family", "hand_tools"):
            with as_user("manager"):
                product_kinds.add_kind("hand_tools")
            keep()
        base_item("W-CHISEL", 45)
        name = product_in_the_pim(
            title,
            "hand_tools",
            "w_tools",
            {"W-CHISEL": {"model_size": "18 mm"}},
            "A chisel for the practice shop.",
            details={
                "material": ["steel", "wood"],
                "used_for": "Cutting joints in wood",
                "length": {"value": 24, "uom": "Centimeter"},
                "set_contents": "1 chisel\n1 cap for the blade",
                "warranty": "1_year",
                "warranty_by": "seller",
            },
            features=["Holds its edge", "Fits the hand"],
        )
    profile = frappe.db.get_value(PROFILE, {"product_model": name}, "name") or store_plan(name, "Simple")
    to_the_shop(profile)
    number = number_at_shop("PIM Product Model", name) or number_at_shop("PIM Listing", listings_of(name)[0])
    check(number, "The product reached the shop", [(row.status, row.last_error) for row in changes(status=("!=", "Sent"))])
    if not number:
        return
    at_shop = shop.product(number)["cetech_details"]
    texts = {code: row["text"] for code, row in at_shop["details"].items()}
    wanted = {"material": "Steel, Wood", "model_size": "18 mm", "used_for": "Cutting joints in wood", "length": "24 cm", "warranty": "1 year", "warranty_by": "The shop that sold it"}
    check({code: texts.get(code) for code in wanted} == wanted, "Each detail of the PIM is in the shop's field of the same code", texts)
    check(at_shop["features"] == ["Holds its edge", "Fits the hand"], "Its key features are there", at_shop["features"])
    check(all(row["pim"] for row in at_shop["details"].values()), "The shop knows that they are the PIM's, so nobody types over them there")
    shop.publish(number)
    _status, html = shop.page(shop.product(number)["permalink"].replace(shop.ADDRESS, ""))
    missing = [words for words in ("Key features", "Specifications", "What&#039;s in the box", "Warranty", "1 cap for the blade", "24 cm") if words not in html and words.replace("&#039;", "'") not in html]
    check(not missing, "A visitor reads them on the product's page", missing)
    check("Compatibility" not in html and "Downloads and manuals" not in html, "and no title without anything under it")
    switch(send_product_details=0)
    before = shop.product(number)["cetech_details"]["details"]
    to_the_shop(profile)
    check(shop.product(number)["cetech_details"]["details"] == before, "With the box unticked a sending leaves the shop's fields as they are")


def follow_approvals(again=False):
    """The minute's look at new approvals. ``again``: the hour until what waits is tried again is skipped."""
    from cetech_commerce_bridge.woocommerce import auto_send

    if again:
        frappe.db.set_value(auto_send.RECORD, {"external_instance": STORE, "state": auto_send.WAITS}, "looked_on", "2026-01-01", update_modified=False)
    counts = auto_send.follow_approvals(STORE)
    keep()
    send()
    return counts


def look_at_arrivals():
    """The look of every five minutes at what the store app has just made at the shop."""
    from cetech_commerce_bridge.woocommerce import arrivals

    counts = arrivals.look(STORE)
    keep()
    send()
    return counts


def what_waits(doctype, product, field):
    """What the store app wrote down about this product: [(state, words)], the main product first."""
    rows = frappe.get_all(doctype, filters={"external_instance": STORE, "product_model": product}, fields=["state", field], order_by="creation")
    return [(row.state, row[field]) for row in rows]


@journey
def an_approved_product_goes_on_sale_by_itself():
    """Approved in the PIM, sent, and put on sale once it is complete, with nobody pressing anything in between."""
    if not frappe.get_meta(CONNECTION).has_field("publish_arrivals"):
        print("  --    skipped: this store app is older than Send Approved Products by Themselves", flush=True)
        return
    from cetech_commerce_bridge import delivery_setup
    from cetech_commerce_bridge.woocommerce.publishing import send_missing_categories
    from cetech_pim.services import simple
    from prepare import stocked_item

    approved, arrival = "Bridge Approved Product", "Bridge New Arrival"
    switch(sending_allowed=1, send_prices=1, send_stock=1, send_approved=1, publish_arrivals=1, new_products_arrive_as="Pending Review")
    stamp = int(time.time())
    code, title = f"W-SELF-{stamp}", f"Practice saw {stamp}"
    stocked_item(stamp, code, 33, 10, 0)
    name = product_in_the_pim(title, "w_tool", "w_tools", {code: {}}, "A saw nobody sends by hand.")
    follow_approvals()
    found = what_waits(approved, name, "why")
    if found and found[0][0] == "Waits":
        check("Send missing categories" in found[0][1], "A category the shop lacks is not made by itself: the product waits and says so", found)
        with as_user("manager"):
            send_missing_categories(frappe.db.get_value(PROFILE, {"product_model": name}, "name"))
        keep()
        send()
        follow_approvals(again=True)
    number = number_at_shop("PIM Product Model", name)
    if not check(number, "The approved product is at the shop: its store plan was made and sent with nobody pressing", what_waits(approved, name, "why")):
        return
    made = shop.product(number)
    marks = {row["key"]: row["value"] for row in made["meta_data"]}
    check((made["status"], made["catalog_visibility"], marks.get("_cetech_new_arrival")) == ("pending", "visible", "1"), "It arrived as Pending review, marked as new", (made["status"], made["catalog_visibility"]))
    address = made["permalink"].replace(shop.ADDRESS, "")
    check("single_add_to_cart_button" not in shop.page(address)[1], "A visitor does not get its page yet", shop.page(address)[0])
    look_at_arrivals()
    words = what_waits(arrival, name, "missing")[0]
    check(words[0] == "Not Complete Yet" and "no price" in words[1] and "no stock figure" in words[1], "Without a price and stock it stays there, and what is missing is written down", words[1])
    send_prices()
    receive(code, 5)
    send_stock()
    for setup in delivery_setup.counting_setups(STORE):  # an earlier run's
        frappe.db.set_value(delivery_setup.SETUP, setup, "enabled", 0)
    keep()
    look_at_arrivals()
    words = what_waits(arrival, name, "missing")[0]
    check(words == ("Not Complete Yet", "This shop has no delivery set-up that a person has checked."), "With a price and stock, only the delivery set-up is missing", words)
    check(shop.product(number)["status"] == "pending", "And the shop still holds it as Pending review")
    setup = frappe.db.get_value(delivery_setup.SETUP, {"external_instance": STORE, "country": "Ghana"})
    if setup:
        frappe.db.set_value(delivery_setup.SETUP, setup, "enabled", 1)
    else:
        choices = [{"title": "Delivery in Ghana", "kind": delivery_setup.DELIVERY}]
        with as_user("manager"):
            setup = frappe.get_doc({"doctype": delivery_setup.SETUP, "external_instance": STORE, "country": "Ghana", "choices": choices}).insert()
            delivery_setup.confirm(setup.name)
    keep()
    look_at_arrivals()
    now = shop.product(number)
    status, html = shop.page(now["permalink"].replace(shop.ADDRESS, ""))
    check(now["status"] == "publish" and status == 200 and shop.shown_price(html) == 33 and "single_add_to_cart_button" in html, "Once a person has checked the delivery set-up it goes on sale by itself, and a visitor can buy it", (now["status"], status, shop.shown_price(html)))
    shop.api("PUT", f"products/{number}", {"status": "draft"})
    look_at_arrivals()
    look_at_arrivals()
    check(shop.product(number)["status"] == "draft", "Shop staff take it off sale again, and the store app leaves it so")
    shop.api("PUT", f"products/{number}", {"status": "publish"})
    with as_user("manager"):
        simple.make_changes(name)
    with as_user("editor"):
        simple.save(name, {"text": {"short_description": "Newer words for the saw."}})
    keep()
    follow_approvals()
    check("Newer words" not in shop.product(number)["short_description"], "Words that nobody has approved do not go")
    through_the_checks(name)
    follow_approvals()
    after = shop.product(number)
    check("Newer words" in after["short_description"] and after["status"] == "publish" and after["stock_quantity"] == 5, "Approved again, the change goes by itself and the product stays on sale with its price and stock", (after["status"], after["stock_quantity"]))

    items = {f"W-SELF-{colour}-{stamp}": {"w_colour": colour} for colour in ("Red", "Blue")}
    for step, item in enumerate(items, 1):
        stocked_item(stamp + step, item, 40, 10, 3 if step == 1 else 0)
    paint = product_in_the_pim(f"Practice stain {stamp}", "w_paint", "w_paints", items, "A stain nobody sends by hand.")
    follow_approvals()
    if what_waits(approved, paint, "why")[0][0] == "Waits":
        with as_user("manager"):
            send_missing_categories(frappe.db.get_value(PROFILE, {"product_model": paint}, "name"))
        keep()
        send()
        follow_approvals(again=True)
    main = number_at_shop("PIM Product Model", paint)
    if check(main, "A product with two colours goes by itself too", what_waits(approved, paint, "why")):
        send_prices()
        send_stock()
        look_at_arrivals()
        colours = {row["attributes"][0]["option"]: row["status"] for row in shop.variations(main)}
        check(colours == {"Red": "publish", "Blue": "draft"} and shop.product(main)["status"] == "pending", "The colour that is in stock goes on sale first, the other one waits, and so does the main product", colours)
        look_at_arrivals()
        now = shop.product(main)
        html = shop.page(now["permalink"].replace(shop.ADDRESS, ""))[1]
        check(now["status"] == "publish" and "variations_form" in html and "Red" in html, "Then the main product, with a colour to choose", what_waits(arrival, paint, "missing"))
    left = changes(status=("not in", ("Sent", "Replaced")))
    check(not left, "Nothing is left on the send list", [(row.title, row.status, row.held_for, row.last_error) for row in left])
    switch(send_approved=0, publish_arrivals=0, new_products_arrive_as="Draft")
    check(not what_waits(arrival, paint, "missing") or all(state != "Not Complete Yet" for state, _words in what_waits(arrival, paint, "missing")), "Unticked, what had not gone on sale is left to a person", what_waits(arrival, paint, "missing"))


@journey
def a_guest_buys_and_the_order_reaches_erpnext():
    """Tests 7, 8 and 10: basket, checkout with a delivery charge, and a draft Sales Order of the same total."""
    number = hammer_at_shop()
    price, tape_price = GOODS["W-HAMMER"][0], GOODS["W-TAPE"][0]
    tape = shop.own_product("W-TAPE", "Practice tape", tape_price, GOODS["W-TAPE"][2])
    shop.delivery_choices()
    switch(read_orders_hourly=1)
    at_first, on_shelf = shop.product(number)["stock_quantity"], shelf("W-HAMMER")
    shopper = shop.Shopper()
    shopper.add(number, 1)
    check(shopper.status == 201, "A guest who is not signed in puts the hammer in the basket", shopper.status)
    cart = shopper.set_quantity(shopper.cart(), shop.product(number)["sku"], 2)
    shopper.add(tape, 1)
    check(shopper.status == 201 and sorted(row["quantity"] for row in shopper.cart()["items"]) == [1, 2], "Two hammers after a change of quantity, and a product the shop made itself, whose SKU is its ERPNext Item code")
    shopper.deliver_to_me()
    cart = shopper.cart()
    offered = sorted(rate["method_id"] for package in cart["shipping_rates"] for rate in package["shipping_rates"])
    check(offered == ["flat_rate", "local_pickup"], "The checkout offers delivery and collection", offered)
    cart = shopper.choose_delivery(cart, "flat_rate")
    total = int(cart["totals"]["total_price"]) / 10 ** cart["totals"]["currency_minor_unit"]
    expected = 2 * price + tape_price + 15
    check(total == expected and cart["totals"]["currency_code"] == "GHS", "The basket adds up: goods and the delivery charge, in cedis", f"{total} of {expected}")
    answer = shopper.pay("cod", "Please call before you come.")
    order_number = answer.get("order_id")
    check(order_number and answer.get("status") == "processing", "The order is placed, to be paid on delivery", f"{order_number}, {answer.get('status')}, {str(answer.get('message') or '')[:200]}")
    if not order_number:
        return
    at_shop = shop.order(order_number)
    status, html = shop.page(f"checkout/order-received/{order_number}/?key={at_shop['order_key']}")
    check(status == 200 and "order-received" in html, "The customer gets the shop's Order received page", status)
    check(shop.product(number)["stock_quantity"] == at_first - 2, "The shop took the two hammers off its own figure at once", f"{at_first} to {shop.product(number)['stock_quantity']}")
    counts = read_orders()
    kept = store_order(order_number)
    check(kept.intake_state == "Made" and kept.sales_order, "The next reading keeps the order and makes its Sales Order", f"{counts}, {kept.intake_state}, {kept.problem}")
    if not kept.sales_order:
        return
    made = frappe.get_doc("Sales Order", kept.sales_order)
    check(made.docstatus == 0, "The Sales Order is a draft: a person looks at it before anything is promised or booked")
    lines = sorted((row.item_code, row.qty, flt(row.rate)) for row in made.items)
    check(lines == [("W-HAMMER", 2, price), ("W-TAPE", 1, tape_price)], "Its lines are the right stock items, quantities and the prices the customer accepted", lines)
    charge = [row for row in made.taxes if row.charge_type == "Actual"]
    check(len(charge) == 1 and flt(charge[0].tax_amount) == 15 and charge[0].account_head.startswith("Delivery Income"), "The delivery charge is one row into the delivery income account", [(row.account_head, row.tax_amount) for row in charge])
    check(flt(made.grand_total) == flt(at_shop["total"]) == expected, "Its total is the shop's total to the pesewa", f"{made.grand_total} and {at_shop['total']}")
    check(flt(made.net_total) < flt(made.total) and flt(made.total) == 2 * price + tape_price, "VAT and the levies are inside the prices, not added on top", f"net {made.net_total} of {made.total}")
    person = frappe.db.get_value("Customer", made.customer, ["customer_name", "customer_group"], as_dict=True)
    address = frappe.db.get_value("Address", made.shipping_address_name, ["address_line1", "city", "country", "phone"], as_dict=True)
    check(person.customer_name == "Ama Practice" and address and address.address_line1 == "12 Practice Road" and address.city == "Accra", "The customer and where to deliver are on it", f"{person}, {address}")
    check(made.company == OWNER and made.set_warehouse == WAREHOUSE and made.get("sales_channel") == CHANNEL and made.po_no == f"Store order {order_number}", "It is booked for the right company, shelf and sales channel, under the shop's order number", f"{made.company}, {made.set_warehouse}, {made.get('sales_channel')}, {made.po_no}")
    said = " ".join(frappe.get_all("Comment", filters={"reference_doctype": "Sales Order", "reference_name": made.name}, pluck="content"))
    check("Please call before you come." in said and "Delivery in Ghana" in said, "The customer's note and the delivery choice are written on it")
    check(kept.payment_method == "cod" and not kept.date_paid, "The store order says how it will be paid, and that it is not paid yet", f"{kept.payment_method}, {kept.date_paid}")
    again = read_orders()
    check(len(drafts_for(order_number)) == 1 and not again.get("made"), "Reading the same order again makes no second Sales Order", again)
    send_stock()
    check(shop.product(number)["stock_quantity"] == at_first - 2 and shelf("W-HAMMER") == on_shelf, "The stock round does not give the two sold hammers back to the shop, though ERPNext still has them on the shelf", f"shop {at_first} to {shop.product(number)['stock_quantity']}, shelf still {shelf('W-HAMMER')}")
    return order_number


@journey
def erpnext_delivers_and_the_shop_is_told():
    """Test 11: the draft is submitted, the goods leave by a Delivery Note, and the shop's order becomes Completed."""
    number = hammer_at_shop()
    switch(read_orders_hourly=1, tell_store_completed=1)
    at_first, on_shelf = shop.product(number)["stock_quantity"], shelf("W-HAMMER")
    order_number = buy([(number, 1)])
    read_orders()
    made = sales_order_of(order_number)
    check(made is not None, "The order is a draft Sales Order in ERPNext")
    if not made:
        return
    with as_user("salesperson"):
        frappe.get_doc("Sales Order", made.name).submit()
    keep()
    send_stock()
    check(shop.product(number)["stock_quantity"] == at_first - 1, "Submitted, the hammer is reserved in ERPNext, and the shop's figure stays right", shop.product(number)["stock_quantity"])
    check(shop.order(order_number)["status"] == "processing", "The shop's order is still Processing while nothing has left")
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    with as_user("storekeeper"):
        note = make_delivery_note(made.name)
        note.insert()
        note.submit()
    keep()
    send()
    check(shelf("W-HAMMER") == on_shelf - 1, "The Delivery Note takes the hammer off the shelf in ERPNext", f"{on_shelf} to {shelf('W-HAMMER')}")
    check(shop.order(order_number)["status"] == "completed", "The shop's order is Completed, which sends the customer the shop's own e-mail", shop.order(order_number)["status"])
    send_stock()
    check(shop.product(number)["stock_quantity"] == at_first - 1, "The hammer is counted once: the shop's figure is one less, not two", f"{shop.product(number)['stock_quantity']} of {at_first}")
    again = read_orders()
    kept = store_order(order_number)
    check(kept.intake_state == "Made" and len(drafts_for(order_number)) == 1 and kept.store_status == "completed", "The next reading sees the order Completed and asks nothing of anybody", f"{again}, {kept.intake_state}, {kept.problem}")
    switch(tell_store_completed=0)


@journey
def the_same_order_arrives_twice():
    """Test 15: the shop's own signed message, the same message again, a forged one and a reading: one Sales Order."""
    import base64
    import hashlib
    import hmac

    number = hammer_at_shop()
    secret = "practice-only-message-secret-0001"
    switch(read_orders_hourly=1, webhook_secret=secret)
    address = frappe.get_doc(CONNECTION, STORE).webhook_address
    check(address.startswith("https://erp.woo.test/api/method/") and f"store={STORE}" in address, "The connection shows the address the shop is to send its messages to")
    shop.send_messages_to(address, secret)
    before = frappe.db.count("Bridge Incoming Message", {"external_instance": STORE})
    order_number = buy([(number, 1)])
    ran = shop.run_queue()  # a real shop sends its messages from its background queue, a moment after the order
    frappe.db.rollback()
    arrived = frappe.get_all("Bridge Incoming Message", filters={"external_instance": STORE, "business_key": f"order:{order_number}"}, fields=["name", "topic", "status", "genuine", "times_received"])
    check(arrived and all(row.genuine for row in arrived), "The real shop's own signed messages for the new order are let in, and kept once", [(row.topic, row.status, row.times_received) for row in arrived] or f"queue ran {ran}, kept {frappe.db.count('Bridge Incoming Message', {'external_instance': STORE}) - before}")
    read_messages()
    made = drafts_for(order_number)
    check(len(made) == 1 and store_order(order_number).intake_state == "Made", "From the message alone, with no reading, the order has its draft Sales Order", made)
    body = json.dumps(shop.order(order_number)).encode()

    def deliver_message(signature=None, topic="order.updated"):
        signed = signature or base64.b64encode(hmac.new(secret.encode(), body, hashlib.sha256).digest()).decode()
        headers = {"Content-Type": "application/json", "X-WC-Webhook-Topic": topic, "X-WC-Webhook-Signature": signed, "X-WC-Webhook-Source": shop.ADDRESS + "/"}
        return requests.post(address, data=body, headers=headers, timeout=60).status_code

    kept_before = frappe.db.count("Bridge Incoming Message", {"external_instance": STORE})
    answers = [deliver_message(), deliver_message(), deliver_message()]
    frappe.db.rollback()
    kept_after = frappe.db.count("Bridge Incoming Message", {"external_instance": STORE})
    read_messages()
    check(answers == [200, 200, 200] and kept_after - kept_before <= 1, "The same message three times over is answered each time and kept at most once", f"{answers}, {kept_after - kept_before} kept")
    forged = deliver_message(signature=base64.b64encode(b"not the shop").decode())
    check(forged == 401, "A message that is not signed with the shop's secret is turned away", forged)
    read_orders()
    read_messages()
    check(len(drafts_for(order_number)) == 1, "After all of that, and a reading on top, the order still has exactly one Sales Order", drafts_for(order_number))
    refused = [row for row in frappe.get_all("Bridge Incoming Message", filters={"external_instance": STORE}, fields=["status", "topic", "last_error"]) if row.status not in ("Handled", "Repeat")]
    check(not refused, "No message is left waiting or failed", refused[:3])
    shop.stop_messages()
    switch(webhook_secret="")


@journey
def a_payment_taken_online():
    """Test 9: an order paid through a payment company gets a draft Payment Entry; a doubtful payment waits for a person."""
    number = hammer_at_shop()
    reference = f"PRACTICE-{int(time.time())}"
    rows = [{"payment_method": "paystack", "mode_of_payment": "Bank Transfer", "account": frappe.db.get_value("Account", {"company": OWNER, "account_name": "Paystack Clearing"})}]
    switch(read_orders_hourly=1, make_payment_entries=1, payment_accounts=rows)
    paid = shop.as_a_gateway_leaves_it([(number, 1)], reference=reference)
    check(paid["status"] == "processing" and paid["date_paid"] and paid["transaction_id"] == reference, "The shop holds a paid order with its payment reference", f"{paid['status']}, {paid['transaction_id']}")
    read_orders()
    made = sales_order_of(paid["id"])
    kept = store_order(paid["id"])
    check(made is not None and kept.transaction_id == reference and kept.date_paid, "Its draft Sales Order is made, and the store order keeps the reference and the day it was paid", f"{kept.intake_state}, {kept.problem}")
    if not made:
        return
    none_yet = frappe.get_all("Payment Entry", filters={"reference_no": reference}, pluck="name")
    with as_user("salesperson"):
        frappe.get_doc("Sales Order", made.name).submit()
    keep()
    entries = frappe.get_all("Payment Entry", filters={"reference_no": reference}, fields=["name", "docstatus", "paid_amount", "paid_to", "party", "mode_of_payment"])
    right = len(entries) == 1 and entries[0].docstatus == 0 and flt(entries[0].paid_amount) == flt(paid["total"]) and entries[0].paid_to == rows[0]["account"] and entries[0].party == made.customer
    check(not none_yet and right, "When a person submits the Sales Order, a draft Payment Entry of the paid amount is made into the payment company's account, under the reference", entries)
    no_reference = shop.as_a_gateway_leaves_it([(number, 1)], reference="")
    same_reference = shop.as_a_gateway_leaves_it([(number, 1)], reference=reference)
    read_orders()
    first, second = store_order(no_reference["id"]), store_order(same_reference["id"])
    check(first.intake_state == PERSON and not first.sales_order and "no payment reference" in (first.problem or ""), "An order marked paid by the payment company without any reference waits for a person", first.problem)
    check(second.intake_state == PERSON and not second.sales_order and reference in (second.problem or ""), "A second order carrying the same payment reference waits for a person: one payment never counts twice", second.problem)
    from cetech_commerce_bridge.woocommerce.orders import accept_payment, make_sales_orders

    with as_user("salesperson"):
        accept_payment(first.name, "Looked it up at the payment company: paid.")
        make_sales_orders(names=[first.name])
    keep()
    check(store_order(no_reference["id"]).intake_state == "Made" and len(drafts_for(no_reference["id"])) == 1, "Once a Sales Manager has checked the payment and says so, its draft is made", store_order(no_reference["id"]).problem)
    switch(make_payment_entries=0)


@journey
def orders_not_paid_cancelled_refunded_or_changed():
    """Orders that must not simply become sales: each is left alone, or put in front of a person, with words."""
    number = hammer_at_shop()
    switch(read_orders_hourly=1)
    at_first = shop.product(number)["stock_quantity"]
    bank = {"method": "bacs", "title": "Direct bank transfer", "paid": False, "reference": ""}
    waiting = shop.as_a_gateway_leaves_it([(number, 1)], status="pending", **bank)
    failed = shop.as_a_gateway_leaves_it([(number, 1)], status="failed", **bank)
    dropped = shop.as_a_gateway_leaves_it([(number, 1)], status="pending", **bank)
    shop.set_status(dropped["id"], "cancelled")
    read_orders()
    states = {key: (store_order(row["id"]).intake_state, bool(store_order(row["id"]).sales_order)) for key, row in (("pending", waiting), ("failed", failed), ("cancelled", dropped))}
    check(states == {"pending": ("Waiting", False), "failed": ("Waiting", False), "cancelled": ("Not for ERPNext", False)}, "An order not paid yet, one whose payment failed and one cancelled before anybody saw it get no Sales Order", states)
    check("not been paid" in (store_order(waiting["id"]).problem or ""), "The unpaid one says why it waits", store_order(waiting["id"]).problem)
    shop.set_status(waiting["id"], "processing")
    read_orders()
    check(store_order(waiting["id"]).intake_state == "Made" and len(drafts_for(waiting["id"])) == 1, "When the shop marks it paid, the next reading makes its draft", store_order(waiting["id"]).problem)
    shop.set_status(waiting["id"], "cancelled")
    read_orders()
    kept = store_order(waiting["id"])
    draft = frappe.db.get_value("Sales Order", kept.sales_order, "docstatus")
    check(kept.intake_state == PERSON and kept.sales_order in (kept.problem or "") and draft == 0, "Cancelled at the shop after its draft was made: a person is told which Sales Order to cancel, and nothing is deleted behind their back", kept.problem)
    bought = buy([(number, 2)])
    read_orders()
    with as_user("salesperson"):
        frappe.get_doc("Sales Order", sales_order_of(bought).name).submit()
    keep()
    shop.refund(bought, GOODS["W-HAMMER"][0])
    read_orders()
    kept = store_order(bought)
    check(kept.intake_state == PERSON and kept.payment_problem and "refunded" in (kept.problem or ""), "Part of an order refunded at the shop after its Sales Order: a person is told how much, and the Sales Order is not changed by itself", kept.problem)
    # A paid order that the shop's staff put on hold to change it. (One that is on hold because nobody has seen
    # its money has no draft yet: the journey of Mobile Money confirmed by hand.)
    held = shop.as_a_gateway_leaves_it([(number, 1)], reference=f"PRACTICE-H{int(time.time())}")
    shop.set_status(held["id"], "on-hold")
    read_orders()
    draft = sales_order_of(held["id"])
    first_total = flt(draft.grand_total) if draft else None
    line = shop.order(held["id"])["line_items"][0]
    shop.api("PUT", f"orders/{held['id']}", {"line_items": [{"id": line["id"], "quantity": 3, "total": f"{3 * GOODS['W-HAMMER'][0]:.2f}"}]})
    read_orders()
    kept = store_order(held["id"])
    told = kept.intake_state == PERSON and draft and draft.name in (kept.problem or "") and "is now" in (kept.problem or "")
    check(first_total and told and flt(frappe.db.get_value("Sales Order", draft.name, "grand_total")) == first_total, "An order the shop's staff change after its draft was made (two more hammers on a paid order they had put on hold) is put in front of a person, with both totals; the draft is not changed behind their back", f"draft {first_total}, shop now {shop.order(held['id'])['total']}, state {kept.intake_state}, {kept.problem}")
    code = f"W-NEW-{int(time.time())}"  # a new one on every run
    unknown = shop.own_product(code, "Practice product ERPNext has never heard of", 9, 5)
    stray = buy([(unknown, 1), (number, 1)])
    read_orders()
    kept = store_order(stray)
    check(kept.intake_state == PERSON and not kept.sales_order and code in (kept.problem or ""), "An order with a product ERPNext does not know gets no half Sales Order: it waits, and names the SKU", kept.problem)
    from cetech_commerce_bridge.woocommerce.orders import make_sales_orders

    base_item(code, 9)
    with as_user("salesperson"):
        make_sales_orders(names=[kept.name])
    keep()
    check(store_order(stray).intake_state == "Made" and len(drafts_for(stray)) == 1, "Once the stock item exists, a Sales Manager presses Make draft Sales Orders and it goes through", store_order(stray).problem)
    send_stock()
    open_pieces = 2 + 3 + 1  # the refunded order's two, the changed order's three, the last order's one
    check(shop.product(number)["stock_quantity"] <= at_first - 3, "Through all of this the shop's stock figure never went back up above what is really free", f"{at_first} at first, {shop.product(number)['stock_quantity']} now, {open_pieces} pieces in open orders")


MOBILE_MONEY = "Mobile Money (manual)"


def said_on(sales_order):
    """What the store app wrote on a Sales Order as comments, in one string."""
    return " | ".join(
        frappe.get_all("Comment", filters={"reference_doctype": "Sales Order", "reference_name": sales_order, "comment_type": "Comment"}, pluck="content")
    )


@journey
def mobile_money_that_the_shops_staff_confirm_by_hand():
    """An order whose money a person has to see first is on hold at the shop: no draft Sales Order, and nothing to pack, until the shop says it is paid."""
    from cetech_commerce_bridge import simple

    number = hammer_at_shop()
    switch(read_orders_hourly=1)
    # WooCommerce's own method for a payment that a person confirms, under the name customers see.
    shop.payment_method("bacs", MOBILE_MONEY)
    enough("W-HAMMER", 12)
    free = may_be_sold("W-HAMMER")

    first = buy([(number, 2)], method="bacs")
    at_shop = shop.order(first)
    check(at_shop["status"] == "on-hold" and not at_shop["date_paid"] and at_shop["payment_method_title"] == MOBILE_MONEY, "A guest who chooses Mobile Money at the checkout leaves an order On hold at the shop, with no day paid", f"{at_shop['status']}, paid {at_shop['date_paid']}, {at_shop['payment_method_title']}")
    read_orders()
    kept = store_order(first)
    check(kept.intake_state == "Waiting" and not kept.sales_order and not drafts_for(first), "ERPNext reads it and makes no draft Sales Order", f"{kept.intake_state}, {kept.sales_order}")
    check("waiting for this order's money" in (kept.problem or "") and "Pack nothing for it yet" in (kept.problem or "") and MOBILE_MONEY in (kept.problem or ""), "The store order says the shop is waiting for the money, by which payment method, and that nothing is to be packed", kept.problem)
    check(may_be_sold("W-HAMMER") == free - 2, "Its two hammers count as taken in the stock figure the shop is told, though no Sales Order holds them", f"{free} before, {may_be_sold('W-HAMMER')} now")
    with as_user("salesperson"):
        groups = {group["key"]: [row["name"] for row in group["rows"]] for group in simple.home()["groups"] if group.get("kind") == "orders"}
        step = simple.order(kept.name)["next"]
    everywhere = [name for names in groups.values() for name in names]
    to_shop = all(button["action"] == "shop" for button in step["buttons"])
    check(kept.name not in everywhere and step["title"] == "Waits for its money" and to_shop, "On Orders and Shops it is in nobody's list to pack or book; its own page says that it waits for its money, and its only button leads to the shop", f"{step['title']}, {[button['label'] for button in step['buttons']]}")
    read_orders()
    check(store_order(first).intake_state == "Waiting" and not drafts_for(first), "Read again while it waits: still no draft")

    shop.set_status(first, "processing")
    at_shop = shop.order(first)
    check(at_shop["status"] == "processing" and at_shop["date_paid"], "When the shop's staff have seen the money and set the order to Processing, WooCommerce itself gives it its day paid", f"{at_shop['status']}, paid {at_shop['date_paid']}")
    read_orders()
    kept, made = store_order(first), sales_order_of(first)
    check(made is not None and made.docstatus == 0 and len(drafts_for(first)) == 1 and kept.intake_state == "Made" and not kept.problem, "The next reading makes its one draft Sales Order, and nothing waits for a person", f"{kept.intake_state}, {kept.problem}")
    if made:
        check(f"payment method {MOBILE_MONEY}, no payment reference" in said_on(made.name), "The draft says how it was paid, and that the shop holds no payment reference", said_on(made.name))
    check(may_be_sold("W-HAMMER") == free - 2, "The two hammers are counted once, now through the draft", f"{may_be_sold('W-HAMMER')}")

    reference = f"MOMO-{int(time.time())}"
    second = buy([(number, 1)], method="bacs")
    read_orders()
    waited = not drafts_for(second)
    answer = shop.money_seen(second, reference)
    at_shop = shop.order(second)
    check(answer["done"] and at_shop["status"] == "processing" and at_shop["date_paid"] and at_shop["transaction_id"] == reference, "A payment method's own staff page says the payment is complete, with the reference the shop keeps for the money: Processing, a day paid and the reference", f"{at_shop['status']}, {at_shop['transaction_id']}")
    read_orders()
    made = sales_order_of(second)
    check(waited and made is not None and len(drafts_for(second)) == 1 and f"payment reference {reference}" in said_on(made.name), "It waited without a draft; now its draft is made and names the payment reference", said_on(made.name) if made else store_order(second).problem)

    third = buy([(number, 1)], method="bacs")
    read_orders()
    shop.money_seen(third, reference)
    read_orders()
    kept = store_order(third)
    check(kept.intake_state == PERSON and not kept.sales_order and reference in (kept.problem or "") and "look where the money came in" in (kept.problem or ""), "The same reference given for a second order waits for a person: one payment never counts twice, and the words do not send anybody to Paystack", kept.problem)
    from cetech_commerce_bridge.woocommerce.orders import deal_with

    with as_user("salesperson"):
        deal_with(kept.name, "Practice: the reference was typed twice by mistake; the customer paid again.")
    keep()

    before = may_be_sold("W-HAMMER")
    fourth = buy([(number, 1)], method="bacs")
    read_orders()
    held_one = may_be_sold("W-HAMMER") == before - 1
    shop.set_status(fourth, "cancelled")
    read_orders()
    kept = store_order(fourth)
    check(kept.intake_state == "Not for ERPNext" and not kept.sales_order and not drafts_for(fourth) and not kept.problem, "Cancelled at the shop because the money never came: no Sales Order was ever made, and nobody is asked to do anything", f"{kept.intake_state}, {kept.problem}")
    check(held_one and may_be_sold("W-HAMMER") == before, "Its hammer was held while it waited and is free again", f"{before} before, {may_be_sold('W-HAMMER')} now")

    paid = shop.as_a_gateway_leaves_it([(number, 1)], reference=f"PRACTICE-M{int(time.time())}")
    read_orders()
    made = sales_order_of(paid["id"])
    check(made is not None and len(drafts_for(paid["id"])) == 1 and "payment method Paystack, payment reference PRACTICE-M" in said_on(made.name), "An order paid at once through a payment company gets its draft at the first reading, as before, and the draft names its reference", store_order(paid["id"]).problem)


class PaystackHere:
    """While it lasts, the store app's own question to Paystack is answered from what the practice shop's stand-in
    holds (practice-only.php): its client, its key and its rules are the real ones, only the address is not reached."""

    def __enter__(self):
        from cetech_commerce_bridge.paystack import client

        self.client, self.real = client, client._get
        client._get = self.answer
        return self

    def __exit__(self, *_):
        self.client._get = self.real

    @staticmethod
    def answer(url, key):
        try:
            held = shop.at_paystack(url.rsplit("/", 1)[1])
        except AssertionError:
            return 404, {"status": False, "message": "Transaction reference not found."}
        return 200, {"status": True, "data": held}


@journey
def a_payment_through_paystacks_own_plugin():
    """Test 9, with the real plugin: paid, told twice, forged, not finished, declined, too little, and what each becomes in ERPNext."""
    if not shop.paystack():
        print("  --    Paystack's plugin is not on this practice shop (paystack.zip): nothing walked", flush=True)
        return
    from cetech_commerce_bridge.woocommerce.orders import accept_payment, make_sales_orders

    number = hammer_at_shop()
    enough("W-HAMMER", 15)
    send_stock()
    switch(read_orders_hourly=1)

    paid = buy([(number, 1)], method="paystack")
    reference = shop.payment_opened(paid)
    read_orders()
    kept = store_order(paid)
    check(kept.store_status == "pending" and kept.intake_state == "Waiting" and not kept.sales_order, "A guest who was sent to Paystack and has not paid yet: the order waits, no Sales Order", kept.problem)
    forged = shop.paystack_tells(reference, key_used="somebody else's")
    check(forged == 401 and shop.order(paid)["status"] == "pending", "A message that Paystack did not sign changes nothing at the shop", forged)
    shop.at_paystack(reference, status="success")
    told = shop.paystack_tells(reference)
    held = shop.order(paid)
    check(told == 200 and held["status"] == "processing" and held["date_paid"] and held["transaction_id"] == reference, "Paystack's signed message is enough, also when the customer closed the browser: Processing, a day paid, the reference", f"{held['status']}, {held['transaction_id']}")
    read_orders()
    made = sales_order_of(paid)
    said = said_on(made.name) if made else ""
    check(made and made.docstatus == 0 and reference in said and flt(made.grand_total) == flt(held["total"]), "One draft Sales Order of the shop's total, and it names the payment reference", said[-160:])
    shop.paystack_tells(reference)
    back, leads_to = shop.customer_comes_back(reference)
    read_orders()
    again = shop.order(paid)
    check(back == 302 and "order-received" in leads_to and again["date_paid"] == held["date_paid"] and len(drafts_for(paid)) == 1, "The same message again, and the customer coming back later, change nothing: one payment, one draft", leads_to[:80])

    declined = buy([(number, 1)], method="paystack")
    shop.at_paystack(shop.payment_opened(declined), status="failed")
    shop.customer_comes_back(shop.payment_opened(declined))
    read_orders()
    kept = store_order(declined)
    check(shop.order(declined)["status"] == "failed" and kept.intake_state == "Waiting" and not kept.sales_order, "A declined card: the shop says failed, ERPNext makes nothing", kept.problem)

    refused = shop.payment_opened(declined)
    shop.at_paystack(refused, status="success")  # the same payment page, a second card
    shop.paystack_tells(refused)
    read_orders()
    held, kept = shop.order(declined), store_order(declined)
    check(held["status"] == "processing" and held["transaction_id"] == refused and kept.intake_state == "Made" and len(drafts_for(declined)) == 1, "Declined first and paid with another card on the same Paystack page: the order is paid, with one draft", f"{held['status']}, {kept.intake_state}, {kept.problem}")

    twice = buy([(number, 1)], method="paystack")
    first = shop.payment_opened(twice)
    shop.at_paystack(first, status="failed")
    shop.customer_comes_back(first)
    time.sleep(1.1)  # the plugin names a payment by the order and the second
    went, _where = shop.pay_again(twice)
    second = shop.payment_opened(twice)
    check(went == 302 and second and second != first, "After a declined card the customer opens the order's own pay page: a second payment with a reference of its own", f"{went}, {second != first}")
    shop.at_paystack(first, status="success")  # the first page was still open in another tab, and they paid there
    shop.paystack_tells(first)
    read_orders()
    held, kept = shop.order(twice), store_order(twice)
    check(held["status"] == "processing" and held["transaction_id"] == first and kept.intake_state == "Made" and first in said_on(sales_order_of(twice).name), "Paid on the first page after all, while the second was open: the shop takes it, and the draft names the payment that was made", f"{held['status']}, {held['transaction_id'] == first}, {kept.problem}")
    shop.at_paystack(second, status="success")  # and once more on the second page: the customer paid twice
    shop.paystack_tells(second)
    read_orders()
    again = shop.order(twice)
    check(again["status"] == "processing" and again["transaction_id"] == first and len(drafts_for(twice)) == 1, "Paid a second time on the second page: one order, one draft, the first payment. The second money stands at Paystack alone, and only the daily look through its payments finds it", f"{again['status']}, {again['transaction_id'] == first}, {len(drafts_for(twice))} draft")

    late = buy([(number, 1)], method="paystack")
    read_orders()
    shop.set_status(late, "cancelled")  # as the shop does by itself when nobody has paid after its hour of holding the stock
    read_orders()
    kept = store_order(late)
    check(kept.intake_state == "Not for ERPNext" and not kept.sales_order, "Not paid in time, the shop cancels it: not for ERPNext", kept.problem)
    shop.at_paystack(shop.payment_opened(late), status="success")
    shop.paystack_tells(shop.payment_opened(late))
    read_orders()
    kept = store_order(late)
    check(shop.order(late)["status"] == "processing" and kept.intake_state == "Made" and len(drafts_for(late)) == 1, "Paid after all, later than that: the shop takes the order up again, and so does ERPNext, with one draft", f"{shop.order(late)['status']}, {kept.intake_state}")

    lost = buy([(number, 1)], method="paystack")
    read_orders()
    shop.at_paystack(shop.payment_opened(lost), status="success")  # paid, the browser closed, and Paystack's message never came
    shop.set_status(lost, "cancelled")
    read_orders()
    check(store_order(lost).intake_state == "Not for ERPNext", "Paid, the browser closed and no message came: the shop cancels it after its hour, and ERPNext cannot know", store_order(lost).problem)
    back, leads_to = shop.customer_comes_back(shop.payment_opened(lost))  # what a manager opens, with the reference from Paystack's own list
    read_orders()
    held, kept = shop.order(lost), store_order(lost)
    check(back == 302 and "order-received" in leads_to and held["status"] == "processing" and held["transaction_id"] == shop.payment_opened(lost) and kept.intake_state == "Made" and len(drafts_for(lost)) == 1, "A manager opens the shop's return address with that payment's reference: the shop asks Paystack itself, the order is paid, and its draft comes", f"{held['status']}, {kept.problem}")

    tabs = buy([(number, 1)], method="paystack")
    good = shop.payment_opened(tabs)
    time.sleep(1.1)
    shop.pay_again(tabs)
    bad = shop.payment_opened(tabs)
    shop.at_paystack(good, status="success")
    shop.paystack_tells(good)
    read_orders()
    shop.at_paystack(bad, status="failed")
    shop.customer_comes_back(bad)
    read_orders()
    held, kept = shop.order(tabs), store_order(tabs)
    check(held["status"] == "failed" and held["date_paid"] and held["transaction_id"] == good, "Paid on one page and refused on another that was still open: the plugin turns the paid order to failed", f"{held['status']}, {held['transaction_id']}")
    check(kept.intake_state == PERSON and good in kept.problem and len(drafts_for(tabs)) == 1, "ERPNext keeps its draft and asks a person to look at Paystack before anything is sent", kept.problem)
    shop.set_status(tabs, "processing")
    read_orders()
    with as_user("salesperson"):
        accept_payment(kept.name, "Paystack shows the first payment as successful.")
    keep()
    check(store_order(tabs).intake_state == "Made" and len(drafts_for(tabs)) == 1, "Set right at the shop and checked by a person, the order goes on with the same draft", store_order(tabs).problem)

    if shop.one_payment_at_a_time():
        before, same_second = shop.product(number)["stock_quantity"], buy([(number, 1)], method="paystack")
        answers = shop.both_at_once(shop.payment_opened(same_second))
        held, notes = shop.order(same_second), shop.notes(same_second)
        paid_notes = sum("Payment via Paystack successful" in note for note in notes)
        check(answers == (200, 302) and held["status"] == "processing" and before - shop.product(number)["stock_quantity"] == 1 and paid_notes == 1, "Paystack's message and the customer's return in the same second: with the shop helper one piece leaves the stock, and the payment is noted once", f"{answers}, {held['status']}, stock {before} to {shop.product(number)['stock_quantity']}, noted {paid_notes} times")
    else:
        print("  --    The shop helper cetech-one-payment-at-a-time.php is not on this practice shop: the same second not walked", flush=True)

    stranger = shop.paystack_tells("cart_01PRACTICE_of_another_shop")
    check(stranger == 200, "A message about a payment of another shop on the same Paystack account is taken and changes nothing", stranger)

    little = buy([(number, 1)], method="paystack")
    small = shop.payment_opened(little)
    shop.at_paystack(small, status="success", amount=1000)
    shop.paystack_tells(small)
    held = shop.order(little)
    check(held["status"] == "on-hold" and not held["date_paid"] and held["transaction_id"] == small, "Too little arrived: the shop itself puts the order on hold, with the reference and no day paid", f"{held['status']}, {held['transaction_id']}")
    read_orders()
    kept = store_order(little)
    check(kept.intake_state == "Waiting" and not kept.sales_order and "too little was paid" in (kept.problem or ""), "ERPNext makes nothing for it and says why", kept.problem)
    shop.set_status(little, "processing")
    read_orders()
    kept = store_order(little)
    check(kept.intake_state == PERSON and not kept.sales_order and kept.payment_problem, "Set to Processing at the shop all the same, it waits for a person to compare the money: no Sales Order for goods that are not paid", kept.problem)
    with as_user("salesperson"):
        accept_payment(kept.name, "The customer paid the rest by Mobile Money.")
        make_sales_orders(names=[kept.name])
    keep()
    check(store_order(little).intake_state == "Made" and len(drafts_for(little)) == 1, "Once a person says the payment is right, its draft is made", store_order(little).problem)

    # The store app's own check with Paystack (off unless ticked), on orders this plugin made.
    from cetech_commerce_bridge.paystack import check as with_paystack

    switch(check_paystack=1, paystack_secret_key=shop.PAYSTACK_KEY)
    whole, short = buy([(number, 1)], method="paystack"), buy([(number, 1)], method="paystack")
    for one in (whole, short):
        shop.at_paystack(shop.payment_opened(one), status="success")
        shop.paystack_tells(shop.payment_opened(one))
    shop.at_paystack(shop.payment_opened(short), amount=1000)  # the shop took it as paid; Paystack holds less
    read_orders()
    with PaystackHere():
        with_paystack.check_store(STORE)
    keep()
    first, second = store_order(whole), store_order(short)
    check(first.paystack_result == "Agrees" and first.intake_state == "Made", "Check Payments with Paystack finds the plugin's payment by its reference and agrees", first.paystack_note)
    check(second.paystack_result == "Does Not Agree" and second.intake_state == PERSON, "Where Paystack holds less than the shop says, the order waits for a person", second.problem)
    switch(check_paystack=0)
    shop.payment_method("paystack", "Debit/Credit Cards", on=False)


@journey
def a_sale_at_the_shops_own_till():
    """A sale at the shop's own till is not a web order: it is left out, until the connection asks for till sales too."""
    number = hammer_at_shop()
    switch(read_orders_hourly=1, till_sales_too=0)
    sale = shop.sold_at_the_till([(number, 1)])
    check(sale.get("created_via") == "pos-rest-api" and sale.get("status") == "completed", "The shop holds a till sale among its orders, marked as made at its Point of Sale", f"{sale.get('created_via')}, {sale.get('status')}")
    by_plugin = shop.sold_at_the_till([(number, 1)], plugin=True)
    listed = [row for row in shop.api("GET", "orders", per_page=10, orderby="id", order="desc") if row["id"] == by_plugin["id"]]
    marked = bool(listed) and shop.hidden_field(listed[0], "_is_vitepos") == "Y" and listed[0].get("created_via") != "pos-rest-api"
    check(marked, "The shop's list of orders gives a till plugin's sale with its hidden field (Vitepos: _is_vitepos = Y)", [(row.get("created_via"), row.get("meta_data")) for row in listed])
    web = buy([(number, 1)])
    counts = read_orders()
    left_out = not any(frappe.db.exists(ORDER, f"{STORE}-o-{row['id']}") or drafts_for(row["id"]) for row in (sale, by_plugin))
    check(counts.get("till") == 2 and left_out, "The reading leaves both till sales out: no store order and no Sales Order", counts)
    note = frappe.db.get_value(CONNECTION, STORE, "last_orders_note") or ""
    check("2 of them are sales at the shop's till and were left out" in note, "What the Last Reading Found says that two sales at the till were left out", note)
    check(sales_order_of(web) is not None, "The web order placed beside them gets its draft as before", store_order(web).problem)
    switch(till_sales_too=1)
    later = [shop.sold_at_the_till([(number, 1)]), shop.sold_at_the_till([(number, 1)], plugin=True)]
    read_orders()
    for row, till in zip(later, ("WooCommerce's own till", "the till plugin"), strict=True):
        made = sales_order_of(row["id"])
        said = frappe.get_all("Comment", filters={"reference_doctype": "Sales Order", "reference_name": made.name if made else "-", "comment_type": "Comment"}, pluck="content")
        right = made is not None and made.docstatus == 0 and any("sold at the shop's till, so the customer already has the goods" in words for words in said)
        check(right, f"With Make Draft Sales Orders for Till Sales Too ticked, the next sale at {till} becomes a draft that says the customer already has the goods", said or store_order(row["id"]).problem)
    switch(till_sales_too=0)


def base_item(code, price):
    from prepare import base

    if not frappe.db.exists("Item", code):
        base.item(code, OWNER, {"": price})
        keep()


@journey
def the_shop_does_not_answer():
    """Test 14: the shop is down. Nothing is lost, it is tried again, and it says so until it has gone."""
    number = hammer_at_shop()
    switch(read_orders_hourly=1)
    price = GOODS["W-HAMMER"][0]
    set_price("W-HAMMER", price)  # an earlier run may have stopped half way
    send_prices()
    order_number = buy([(number, 1)])
    set_price("W-HAMMER", price + 3)
    shop.down(20)
    send_prices()
    counts = read_orders()
    tried = [row for row in changes(status="Will Retry")]
    note = frappe.db.get_value(CONNECTION, STORE, "last_orders_note") or ""
    time.sleep(21)
    check(tried and flt(shop.product(number)["regular_price"]) == price, "While the shop is down the new price stays on the send list as Will Retry", [(row.title, row.last_error_code, (row.last_error or "")[:120]) for row in tried])
    check(not counts.get("made") and "stopped" in note and not frappe.db.exists(ORDER, f"{STORE}-o-{order_number}"), "The order reading stops and says so on the connection", note[:200])
    waited = frappe.db.get_value(CHANGE, tried[0].name, ["attempts", "next_attempt_after"], as_dict=True) if tried else None
    check(waited and waited.next_attempt_after and waited.next_attempt_after > frappe.utils.now_datetime(), "It has a time for its next try, by itself", waited)
    for row in tried:
        frappe.db.set_value(CHANGE, row.name, "next_attempt_after", frappe.utils.now_datetime(), update_modified=False)  # the minutes of waiting, skipped
    keep()
    send()
    check(flt(shop.product(number)["regular_price"]) == price + 3 and not changes(status=("in", ("Will Retry", "Needs Attention", "Not Confirmed"))), "When the shop is back the same change goes through, once", shop.product(number)["regular_price"])
    read_orders()
    check(store_order(order_number).intake_state == "Made" and len(drafts_for(order_number)) == 1, "The order placed before the outage is read at the next round: none is lost", store_order(order_number).problem)
    set_price("W-HAMMER", price)
    send_prices()


def main():
    site, *wanted = sys.argv[1:] or [None]
    if not site:
        sys.exit(__doc__)
    frappe.init(site=site)
    frappe.connect()
    if not frappe.conf.allow_tests:
        sys.exit("Refused: this site does not have allow_tests, so it may be somebody's.")
    frappe.set_user("Administrator")
    frappe.flags.mute_emails = True
    unknown = [name for name in wanted if name not in JOURNEYS]
    if unknown:
        sys.exit(f"No such journey: {', '.join(unknown)}. There are: {', '.join(JOURNEYS)}")
    for name, function in JOURNEYS.items():
        if wanted and name not in wanted:
            continue
        print(f"\n{name}: {(function.__doc__ or '').strip().splitlines()[0]}", flush=True)
        try:
            function()
        except Exception:
            frappe.db.rollback()
            frappe.set_user("Administrator")
            check(False, "the journey ran to its end", traceback.format_exc()[-1500:])
        keep()
    failed = [what for right, what in results if not right]
    print(f"\n{len(results)} checks, {len(failed)} not as they should be.")
    for what in failed:
        print("  FAIL  " + what)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
