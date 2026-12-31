"""Whole pieces of business, from the shopper or the cashier to the books, on the practice site of start.sh.

From the bench's `sites` folder:

    ../env/bin/python journeys.py <site> [name of a journey ...]

Each journey says what it saw, line by line, and the run ends with 1 when a line is not as it should be. Where
the app offers staff a button, the function behind it is called. The timed work is called here too, because
the practice bench has no scheduler. Refused: a site without `allow_tests`.
"""

import io
import json
import logging
import subprocess
import sys
import time
import traceback
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from functools import wraps

import cssutils
import frappe
import medusa
import requests
from frappe.utils import add_days, flt, today
from prepare import DAMAGED, GOODS, MARKET, OWNER, PLANS, PRICES, RECEIVING, REORDER, SHOP, STORE, SUPPLIERS, WAREHOUSES, login

PERSON = "Needs a Person"
SITE = []  # its name, for other threads and processes, which have no frappe.local
JOURNEYS = {}
results = []


def journey(function):
    JOURNEYS[function.__name__] = function
    return function


def check(right, what, seen=""):
    results.append((bool(right), what))
    print(("  ok    " if right else "  FAIL  ") + what + (f"   [{seen}]" if seen != "" else ""), flush=True)
    return right


# What the scheduler and the staff do
# -----------------------------------


def keep():
    frappe.db.commit()
    frappe.local.message_log = []


def send(rounds=20):
    from cetech_commerce_bridge.sending import worker

    for _ in range(rounds):
        done = worker.process_due()
        keep()
        if not done:
            return


def send_stock():
    from cetech_commerce_bridge.medusa import stock

    stock.queue_stock(STORE)
    keep()
    send()


def send_products():
    from cetech_commerce_bridge.medusa import products

    products.queue_products(STORE)
    keep()
    send()


def read_orders():
    from cetech_commerce_bridge.medusa import orders

    orders.read_and_make(STORE)
    keep()


def store_orders(order_id):
    return frappe.get_all("Bridge Store Order", filters={"name": ("like", f"%{order_id}%")}, fields=["*"], order_by="name")


def draft(order_id):
    """The one draft Sales Order of a Medusa order."""
    (row,) = store_orders(order_id)
    if not row.sales_order:
        raise AssertionError(f"no Sales Order: {row.intake_state}, {row.problem}")
    return frappe.get_doc("Sales Order", row.sales_order)


def sku(code):
    return frappe.db.get_value("PIM SKU", {"erp_item": code}, "sku_code") or code


def lines(**quantities):
    """lines(DRILL=2) is two of J-DRILL, by the code the shop knows."""
    return [(sku("J-" + name), quantity) for name, quantity in quantities.items()]


def bought(delivery="Pick up", **quantities):
    order = medusa.order(lines(**quantities), delivery=delivery)
    read_orders()
    return order


def shelf(code, warehouse="Stores - CB"):
    return flt(frappe.db.get_value("Bin", {"item_code": code, "warehouse": warehouse}, "actual_qty"))


def receive(code, quantity, cost, company=SHOP):
    line = {"item_code": code, "qty": quantity, "t_warehouse": WAREHOUSES[company][0], "basic_rate": cost}
    submitted(frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Receipt", "company": company, "items": [line]}))


def shelves_are_filled():
    """The journeys sell more of the goods of prepare.py than they take in, and leave orders that hold some. A
    practice system that was walked a few times has none left to sell, and Medusa refuses the first basket. So where
    a shopper can buy fewer than half of what the goods began with, the shelf is filled up to that figure again."""
    send_stock()
    filled = []
    for code, (company, _price, cost, pieces, *_shops) in GOODS.items():
        short = pieces - medusa.on_offer(sku(code))
        if pieces >= 40 and short > pieces / 2:  # the last piece looks after its own three
            receive(code, short, cost, company)
            filled.append(f"{short} of {code}")
    if filled:
        send_stock()
        print("Earlier runs sold the goods; put on the shelf again: " + ", ".join(filled), flush=True)


def submitted(doc):
    doc.insert()
    doc.submit()
    keep()
    return doc


def part(doc, quantity):
    doc.items[0].qty = quantity
    return submitted(doc)


def refused(action):
    """What the person is told when the action is refused; empty when it went through."""
    try:
        action()
    except Exception as e:
        frappe.db.rollback()
        return frappe.utils.strip_html(str(e)) or repr(e)
    return ""


@contextmanager
def as_the(name):
    """What follows is done by this person's login, with that person's rights."""
    frappe.set_user(login(name))
    try:
        yield
    finally:
        frappe.set_user("Administrator")


def refused_to(name, action):
    """What this person is told when they try; empty when it went through."""
    with as_the(name):
        return refused(action)


def store_line(mode):
    with open("/tmp/store_line", "w") as f:
        f.write(mode)


def total(docs):
    return flt(sum(flt(doc.grand_total) for doc in docs), 2)


# The journeys
# ------------


@journey
def products_reach_the_right_shops():
    from cetech_commerce_bridge.medusa import tax_lines

    tax_lines.queue_tax_lines(STORE)
    keep()
    send_products()
    send_stock()
    shops = {"medusa_cb": "Matlao shop", "medusa_cetech": "CETECH Next.js shop"}
    for code in ("J-DRILL", "J-GLOVE", "J-FAN"):
        wanted = {shop for surface, shop in shops.items() if surface not in GOODS[code][5]}
        seen = medusa.channels(sku(code))
        check(seen == wanted, f"{code} is in every shop, except where the PIM says Not Sold On", sorted(seen))
    before = medusa.on_offer(sku("J-DRILL"))
    receive("J-DRILL", 5, cost=60)
    send_stock()
    after = medusa.on_offer(sku("J-DRILL"))
    check(after == before + 5, "five more on the shelf are five more on offer", (before, after))


@journey
def mobile_money_waits_for_staff():
    order = medusa.order(lines(DRILL=2, BULB=1), "pp_momo_momo", delivery="Next-day")
    read_orders()
    check(not store_orders(order["id"])[0].sales_order, "not paid yet: no Sales Order")
    proof = medusa.send_mobile_money_proof(order["id"])
    read_orders()
    check(not store_orders(order["id"])[0].sales_order, "the shopper says it is paid: still no Sales Order")
    medusa.staff(f"momo/{proof['id']}/confirm", "POST", {})
    read_orders()
    read_orders()
    sale = draft(order["id"])
    check(sale.docstatus == 0 and flt(sale.grand_total, 2) == flt(order["total"], 2), "confirmed by staff: one draft for what was paid", sale.grand_total)
    with as_the("salesperson"):
        frappe.get_doc("Sales Order", sale.name).submit()
        keep()
    entry = frappe.get_doc("Payment Entry", store_orders(order["id"])[0].payment_entry)
    check(entry.docstatus == 0 and "Mobile Money" in entry.paid_to and flt(entry.paid_amount) == flt(sale.grand_total), "a draft Payment Entry into the Mobile Money account", entry.paid_to)

    order = medusa.order(lines(GLOVE=3), "pp_momo_momo")
    proof = medusa.send_mobile_money_proof(order["id"])
    medusa.staff(f"momo/{proof['id']}/reject", "POST", {"reason": "No such payment"})
    read_orders()
    check(not store_orders(order["id"])[0].sales_order, "refused by staff: no Sales Order")


@journey
def paystack_says_it_three_times():
    """The same payment and the same messages many times at one moment make one order, one draft, one payment."""
    from cetech_commerce_bridge.receiving import worker

    cart, asked, orders = medusa.paid_by_paystack(lines(DRILL=1, BULB=2), times=3, delivery="Next-day")
    check(asked["amount"] == round(cart["total"] * 100), "Paystack is asked for the basket's total")
    if not check(len(orders) == 1, "one order at Medusa", len(orders)):
        return
    order = orders[0]
    medusa.wait_for(lambda: medusa.messages_about(order["id"]))
    messages = medusa.messages_about(order["id"])
    with ThreadPoolExecutor(6) as many:
        answers = [answer.status_code for answer in many.map(deliver_message, messages * 4)]
    check(set(answers) == {200}, "Medusa's signed message is taken, four times at once", answers)
    changed = {**messages[0], "body": messages[0]["body"] + " "}
    check(deliver_message(changed).status_code == 401, "a changed message is refused")
    old = {**messages[0], "headers": {**messages[0]["headers"], "x-medusa-timestamp": str(int(time.time()) - 4000)}}
    check(deliver_message(old).status_code == 401, "an old message is refused")

    rounds = ["cetech_commerce_bridge.receiving.worker.process_due"] * 2
    readings = ["cetech_commerce_bridge.medusa.orders.read_and_make"] * 2
    started = [elsewhere(method) for method in rounds] + [elsewhere(method, STORE) for method in readings]
    ended = [process.communicate()[1][-300:] if process.wait() else "" for process in started]
    check(not any(ended), "two rounds and two readings at one moment", [e for e in ended if e] or "")
    worker.process_due()
    keep()
    sale = draft(order["id"])
    check(flt(sale.grand_total, 2) == flt(order["total"], 2), "one draft Sales Order for the full amount", sale.grand_total)
    with as_the("salesperson"):
        frappe.get_doc("Sales Order", sale.name).submit()
        keep()
    entries = frappe.get_all("Payment Entry Reference", filters={"reference_name": sale.name}, pluck="parent")
    paid_to = [frappe.db.get_value("Payment Entry", name, "paid_to") for name in entries]
    check(len(entries) == 1 and "Paystack" in paid_to[0], "one draft Payment Entry, into the Paystack account", paid_to)


def deliver_message(message):
    """The Bridge's answer to a message. Over HTTP, because Frappe's own reading of a request is part of what is tried."""
    return requests.post(
        f"http://127.0.0.1:8000/api/method/cetech_commerce_bridge.receiving.door.receive?store={STORE}",
        data=message["body"].encode(),
        headers={**message["headers"], "Host": SITE[0], "content-type": "application/json"},
        timeout=60,
    )


def elsewhere(method, *args):
    """The method in a process of its own, as a second worker would run it."""
    code = (
        f"import frappe; frappe.init(site={SITE[0]!r}); frappe.connect(); "
        f"frappe.set_user('Administrator'); frappe.get_attr({method!r})(*{args!r}); frappe.db.commit()"
    )
    return subprocess.Popen([sys.executable, "-W", "ignore", "-c", code], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)


@journey
def an_order_sent_in_parts_adds_up():
    """An online order's tax and fee are fixed amounts: the parts together must hold them once."""
    from erpnext.controllers.sales_and_purchase_return import make_return_doc
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note
    from erpnext.stock.doctype.delivery_note.delivery_note import make_sales_invoice

    order = bought("Next-day", DRILL=5)
    sale = draft(order["id"])
    sale.submit()
    keep()
    notes = [part(make_delivery_note(sale.name), 2), part(make_delivery_note(sale.name), 3)]
    invoices = [submitted(make_sales_invoice(note.name)) for note in notes]
    check(total(invoices) == flt(order["total"], 2), "two invoices together are what the shopper paid", [i.grand_total for i in invoices])
    send()
    seen = medusa.staff(f"orders/{order['id']}", fields="id,fulfillment_status")["order"]["fulfillment_status"]
    check(seen in ("fulfilled", "shipped", "delivered"), "Medusa knows that all of it was sent", seen)
    credit = make_return_doc("Sales Invoice", invoices[1].name)
    credit.items[0].qty = credit.items[0].stock_qty = -1
    first = submitted(credit)
    second = submitted(make_return_doc("Sales Invoice", invoices[1].name))
    check(total([invoices[1], first, second]) == 0, "credit notes in two parts give back the invoice, no more", [first.grand_total, second.grand_total])


@journey
def refunds_and_cancelled_orders_reach_a_person():
    order = bought(GLOVE=2)
    medusa.staff(f"orders/{order['id']}/cancel", "POST")
    read_orders()
    (row,) = store_orders(order["id"])
    check(row.intake_state == PERSON and row.problem, "cancelled at the shop after the draft was made", row.problem)
    for amount, submit in ((10, False), (50, False), (10, True), (50, True)):
        order = bought(BULB=2)
        if submit:
            draft(order["id"]).submit()
            keep()
        medusa.refund(order["id"], amount)
        read_orders()
        (row,) = store_orders(order["id"])
        check(row.problem or row.payment_problem, f"{amount} of 50 refunded, {'submitted' if submit else 'draft'} order: a person is told")


@journey
def a_basket_of_two_companies():
    from cetech_commerce_bridge.woocommerce.orders import accept_payment

    order = bought("Next-day", DRILL=1, CEMENT=2)
    rows = store_orders(order["id"])
    check({row.order_company for row in rows} == {SHOP, OWNER}, "each company has an order of its own")
    check(flt(sum(row.total for row in rows), 2) == flt(order["total"], 2), "together they are what was paid")
    check(all(row.payment_problem for row in rows), "the one payment waits for a person")
    for row in rows:
        accept_payment(row.name, "Seen at Paystack")
    keep()
    read_orders()
    for row in store_orders(order["id"]):
        sale = frappe.get_doc("Sales Order", row.sales_order)
        check(sale.company == row.order_company and flt(sale.grand_total, 2) == flt(row.total, 2), f"accepted: a draft at {row.order_company}", sale.grand_total)


@journey
def a_plan_is_sold_by_its_own_company():
    from erpnext.selling.doctype.sales_order.sales_order import make_sales_invoice

    order_id = medusa.pay_for_plan(str(uuid.uuid4()))
    read_orders()
    sale = draft(order_id)
    check((sale.company, flt(sale.grand_total), flt(sale.total_taxes_and_charges)) == (PLANS, 80, 0), "80.00 at the company that sells plans, no VAT")
    sale.submit()
    keep()
    account = frappe.db.get_value("Payment Entry", store_orders(order_id)[0].payment_entry, ["company", "paid_to"])
    check(account and account[0] == PLANS, "paid into that company's own account", account)
    check(submitted(make_sales_invoice(sale.name)).docstatus == 1, "invoiced without a Delivery Note")


@journey
def a_day_at_the_till():
    from erpnext.controllers.sales_and_purchase_return import make_return_doc
    from erpnext.selling.page.point_of_sale import point_of_sale

    if frappe.db.exists("POS Opening Entry", {"user": login("cashier"), "status": "Open", "docstatus": 1}):
        close_shift()
    before = shelf("J-BULB")
    open_shift()
    frappe.set_user(login("cashier"))
    barcode = frappe.db.get_value("Item Barcode", {"parent": "J-BULB"}, "barcode")
    found = point_of_sale.get_items(0, 20, PRICES, "All Item Groups", till(), barcode)["items"]
    check([(row["item_code"], flt(row["price_list_rate"])) for row in found] == [("J-BULB", 25)], "the scanned barcode finds the goods and the price")
    cash = till_sale({"J-BULB": 2}, {"Cash": 60})
    check((flt(cash.grand_total), flt(cash.change_amount), cash.status) == (50, 10, "Paid"), "two bulbs for 50, 60 given, 10 back")
    # ERPNext's screen starts from the cash account of the login's own company, here not the till's.
    elsewhere = frappe.db.get_value("Company", OWNER, "default_cash_account")
    kept = till_sale({"J-BULB": 1}, {"Cash": 30}, account_for_change_amount=elsewhere)
    in_cash = sum(row.debit - row.credit for row in frappe.get_all("GL Entry", {"voucher_no": kept.name, "account": ("like", "Cash%")}, ["debit", "credit"]))
    check((flt(kept.change_amount), in_cash) == (5, 25), "a note of 30 for 25: the books hold 25 in cash, although the screen named another company's cash for the change", (kept.account_for_change_amount, in_cash))
    both = till_sale({"J-GLOVE": 1, "J-BULB": 1}, {"Cash": 20, "Mobile Money": 17})
    check(both.status == "Paid" and flt(both.grand_total) == 37, "one sale paid in two ways")
    channels = set(frappe.get_all("GL Entry", filters={"voucher_no": cash.name}, pluck="sales_channel"))
    check(channels == {"Shop till"}, "every line in the books says Shop till", channels)
    frappe.set_user(login("cashier"))
    back = make_return_doc("Sales Invoice", cash.name)
    back.items[0].qty = back.items[0].stock_qty = -1
    back.set("payments", [{"mode_of_payment": "Cash", "amount": -25}])
    submitted(back)
    check(flt(back.grand_total) == -25 and shelf("J-BULB") == before - 3, "one bulb brought back: cash returned, on the shelf again")
    drawer = close_shift()
    check(drawer == 100 + 50 + 25 + 20 - 25, "the shift closes, and the cash is what is in the drawer", drawer)


def till():
    return frappe.db.get_value("POS Profile", {"company": SHOP})


def open_shift():
    from erpnext.selling.page.point_of_sale import point_of_sale

    frappe.set_user(login("cashier"))
    name = frappe.db.get_value("POS Opening Entry", {"user": login("cashier"), "status": "Open", "docstatus": 1})
    if not name:
        cash = json.dumps([{"mode_of_payment": "Cash", "opening_amount": 100}])
        name = point_of_sale.create_opening_voucher(till(), SHOP, cash)["name"]
        keep()
    frappe.set_user("Administrator")
    return name


def close_shift():
    """Closes the cashier's shift with what it should hold, and says how much cash that is."""
    from erpnext.accounts.doctype.pos_closing_entry.pos_closing_entry import make_closing_entry_from_opening

    shift = open_shift()
    frappe.set_user(login("cashier"))
    closing = make_closing_entry_from_opening(frappe.get_doc("POS Opening Entry", shift))
    for row in closing.payment_reconciliation:
        if row.mode_of_payment == "Cash":  # the closing form adds the cash the shift began with
            row.opening_amount = 100
            row.expected_amount = flt(row.expected_amount) + 100
        row.closing_amount = row.expected_amount
    submitted(closing)
    frappe.set_user("Administrator")
    return next(flt(row.expected_amount) for row in closing.payment_reconciliation if row.mode_of_payment == "Cash")


def till_sale(goods, paid, **values):
    """{"J-BULB": 2} is two bulbs; {"J-BRUSH": (1, "Pack")} is one pack, in a unit the cashier chose or scanned."""
    frappe.set_user(login("cashier"))
    profile = frappe.get_cached_doc("POS Profile", till())
    sale = frappe.new_doc("Sales Invoice")
    sale.update({"is_pos": 1, "is_created_using_pos": 1, "pos_profile": profile.name, "company": SHOP})
    sale.update({"customer": "Walk in", "set_warehouse": profile.warehouse, "update_stock": 1})
    for code, quantity in goods.items():
        quantity, unit = quantity if isinstance(quantity, tuple) else (quantity, None)
        sale.append("items", {"item_code": code, "qty": quantity, "warehouse": profile.warehouse, **({"uom": unit} if unit else {})})
    sale.set_missing_values()
    sale.set("payments", [{"mode_of_payment": way, "amount": amount} for way, amount in paid.items()])
    sale.update(values)
    submitted(sale)
    frappe.set_user("Administrator")
    return sale


@journey
def the_last_piece():
    """Two are kept back, so one of three can be bought online. The till may still sell all three."""
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    code = sku("J-LAST")
    send_stock()
    if (missing := 3 - shelf("J-LAST")) > 0:  # an earlier run sold them
        receive("J-LAST", missing, cost=40)
        send_stock()
    if not check(medusa.on_offer(code) == 1, "one on offer online", medusa.on_offer(code)):
        return
    order = bought(LAST=1)
    sale = draft(order["id"])
    open_shift()
    pieces = shelf("J-LAST")
    till_sale({"J-LAST": pieces}, {"Cash": 90 * pieces})
    send_stock()
    check(medusa.on_offer(code) <= 0, "sold at the till: nothing left on offer online", medusa.on_offer(code))
    check(refused(lambda: medusa.basket([(code, 1)])), "the next shopper cannot put it in the basket")
    sale.submit()
    keep()
    told = refused(lambda: submitted(make_delivery_note(sale.name)))
    check("needed" in told or "stock" in told.lower(), "a Delivery Note for what is not there is refused", told[:120])
    medusa.staff(f"orders/{order['id']}/cancel", "POST")
    sale.reload()
    sale.cancel()
    keep()
    send_stock()
    check(medusa.on_offer(code) == 0, "cancelled on both sides: nothing waits for a piece any more", medusa.on_offer(code))


@journey
def wholesale():
    from erpnext.selling.doctype.quotation.quotation import make_sales_order
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note
    from erpnext.stock.doctype.delivery_note.delivery_note import make_sales_invoice

    builder = wholesale_customer()
    frappe.set_user(login("sales"))
    offer = quotation(builder, 10)
    check(flt(offer.grand_total, 2) == 1080, "ten drills at the price for ten: 1,080", offer.grand_total)
    sale = make_sales_order(offer.name)
    sale.delivery_date = today()
    submitted(sale)
    due = [str(row.due_date) for row in sale.payment_schedule]
    check(due == [str(add_days(today(), 30))], "to be paid in 30 days", due)
    second = make_sales_order(quotation(builder, 5).name)
    second.delivery_date = today()
    told = refused(lambda: submitted(second))
    check("redit" in told, "a second order over the credit limit is refused", told[:120])
    notes = [part(make_delivery_note(sale.name), 4), submitted(make_delivery_note(sale.name))]
    invoices = [submitted(make_sales_invoice(note.name)) for note in notes]
    check(total(invoices) == 1080, "sent and invoiced as 4 and 6: still 1,080", [i.grand_total for i in invoices])
    check(all(i.status == "Unpaid" for i in invoices), "owed, not paid")


def wholesale_customer():
    """A new customer each time: 30 days to pay, 1,500 of credit. Ten or more drills cost 10% less for everybody."""
    template = "Journeys 30 days"
    if not frappe.db.exists("Payment Terms Template", template):
        term = {"due_date_based_on": "Day(s) after invoice date", "credit_days": 30, "invoice_portion": 100}
        frappe.get_doc({"doctype": "Payment Term", "payment_term_name": template, **term}).insert()
        frappe.get_doc({"doctype": "Payment Terms Template", "template_name": template, "terms": [{"payment_term": template, **term}]}).insert()
        rule = {"apply_on": "Item Code", "items": [{"item_code": "J-DRILL"}], "selling": 1, "min_qty": 10}
        price = {"price_or_product_discount": "Price", "rate_or_discount": "Discount Percentage", "discount_percentage": 10}
        frappe.get_doc({"doctype": "Pricing Rule", "title": "Journeys, ten or more", "company": SHOP, "currency": "GHS", **rule, **price}).insert()
    customer = {
        "doctype": "Customer",
        "customer_name": f"Journeys builder {frappe.generate_hash(length=6)}",
        "customer_type": "Company",
        "customer_group": "Commercial",
        "territory": "Ghana",
        "payment_terms": template,
        "credit_limits": [{"company": SHOP, "credit_limit": 1500}],
    }
    name = frappe.get_doc(customer).insert().name
    keep()
    return name


def quotation(customer, quantity):
    offer = frappe.get_doc(
        {
            "doctype": "Quotation",
            "quotation_to": "Customer",
            "party_name": customer,
            "company": SHOP,
            "selling_price_list": PRICES,
            "taxes_and_charges": frappe.db.get_value("POS Profile", till(), "taxes_and_charges"),
            "valid_till": add_days(today(), 14),
            "items": [{"item_code": "J-DRILL", "qty": quantity, "warehouse": "Stores - CB"}],
        }
    )
    offer.set_missing_values()
    return submitted(offer)


# Buying
# ------


RULE = ("po_required", "pr_required")


def buying_rule():
    return tuple(frappe.db.get_single_value("Buying Settings", field, cache=False) for field in RULE)


@contextmanager
def orders_and_receipts_first():
    """Buying Settings as step E3 of the set-up leaves them on production: no receipt and no bill without a Purchase
    Order, and no bill without a receipt. Afterwards they are as they were. In front of a journey, the whole of it."""
    was = buying_rule()
    frappe.db.set_single_value("Buying Settings", dict.fromkeys(RULE, "Yes"))
    keep()
    try:
        yield
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        frappe.db.set_single_value("Buying Settings", dict(zip(RULE, was, strict=True)))
        keep()


def books(*docs):
    """What these documents put in each account of the shop, together: debit less credit, accounts at nought left out."""
    names = [doc.name for doc in docs]
    sums = {}
    for row in frappe.get_all("GL Entry", filters={"voucher_no": ("in", names), "is_cancelled": 0}, fields=["account", "debit", "credit"]):
        sums[row.account] = flt(sums.get(row.account, 0) + row.debit - row.credit, 2)
    return {account.removesuffix(" - CB"): amount for account, amount in sums.items() if amount}


def emails_about(doc):
    return frappe.get_all("Email Queue", filters={"reference_doctype": doc.doctype, "reference_name": doc.name}, pluck="name")


def empty(code):
    """An earlier run left some of these goods: they are written off, so that we have none."""
    for warehouse in ("Stores - CB", RECEIVING, DAMAGED):
        if left := shelf(code, warehouse):
            line = {"item_code": code, "qty": left, "s_warehouse": warehouse}
            submitted(frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Issue", "company": SHOP, "items": [line]}))


def asked_for(code, quantity, by="sales"):
    """A Material Request to buy goods, as shop staff make it when a customer asks for what we do not have."""
    day = add_days(today(), 7)
    line = {"item_code": code, "qty": quantity, "warehouse": "Stores - CB", "schedule_date": day}
    request = {"doctype": "Material Request", "material_request_type": "Purchase", "company": SHOP, "schedule_date": day, "items": [line]}
    with as_the(by):
        return submitted(frappe.get_doc(request))


def quotation_request(request, suppliers=SUPPLIERS):
    """The buyer writes a Request for Quotation to these suppliers from a Material Request. It is a draft, not sent."""
    from erpnext.stock.doctype.material_request.material_request import make_request_for_quotation

    with as_the("buyer"):
        asked = make_request_for_quotation(request.name)
        asked.message_for_supplier = "Please send us your price."
        for supplier in suppliers:
            asked.append("suppliers", {"supplier": supplier, "send_email": 0})
        asked.insert()
        keep()
    return asked


def quoted(asked, supplier, price):
    """The buyer records the price one supplier answered with: a Supplier Quotation."""
    from erpnext.buying.doctype.request_for_quotation.request_for_quotation import make_supplier_quotation_from_rfq

    with as_the("buyer"):
        answer = make_supplier_quotation_from_rfq(asked.name, for_supplier=supplier)
        answer.items[0].rate = price
        return submitted(answer)


def order_sent(order):
    """The buyer sends a Purchase Order, wanted in a week, with the purchase tax the screen puts on a new order."""
    with as_the("buyer"):
        order.schedule_date = add_days(today(), 7)
        for line in order.items:
            line.schedule_date = order.schedule_date
        order.taxes_and_charges = frappe.db.get_value("Purchase Taxes and Charges Template", {"company": SHOP, "is_default": 1})
        order.set_missing_values()
        return submitted(order)


def ordered_from(supplier, code, quantity, price):
    """A Purchase Order straight to one supplier, without asking others first. The unit is the Item's purchase unit."""
    order = frappe.get_doc({"doctype": "Purchase Order", "company": SHOP, "supplier": supplier})
    order.append("items", {"item_code": code, "qty": quantity, "rate": price, "warehouse": "Stores - CB"})
    return order_sent(order)


def arrived(order, quantity, damaged=0):
    """The storekeeper writes down what came for an order: into the place where goods wait, the damaged ones aside. A draft."""
    from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

    with as_the("storekeeper"):
        receipt = make_purchase_receipt(order.name)
        receipt.update({"set_warehouse": RECEIVING, "rejected_warehouse": DAMAGED})
        places = {"warehouse": RECEIVING, "rejected_warehouse": DAMAGED if damaged else None}
        receipt.items[0].update({"received_qty": quantity, "qty": quantity - damaged, "rejected_qty": damaged, **places})
        receipt.insert()
        keep()
    return receipt


def inspected(receipt):
    """The storekeeper checks the goods of a receipt, for each Item that demands it, and answers every reading with yes."""
    from erpnext.controllers.stock_controller import make_quality_inspections

    with as_the("storekeeper"):
        lines = [
            {"item_code": line.item_code, "qty": line.qty, "sample_size": line.qty, "child_row_reference": line.name}
            for line in receipt.items
            if frappe.db.get_value("Item", line.item_code, "inspection_required_before_purchase")
        ]
        for name in make_quality_inspections(SHOP, receipt.doctype, receipt.name, lines, "Incoming"):
            inspection = frappe.get_doc("Quality Inspection", name)
            for reading in inspection.readings:
                reading.reading_value = "yes"
            inspection.save()
            inspection.submit()
        keep()
    return lines


def taken_in(receipt):
    """The storekeeper submits the receipt: the goods are ours and in stock, where they wait."""
    with as_the("storekeeper"):
        receipt.reload()
        receipt.submit()
        keep()
    return receipt


def received(order, quantity, damaged=0):
    """What came for an order, checked where the Item demands it, and taken into stock where goods wait."""
    receipt = arrived(order, quantity, damaged)
    inspected(receipt)
    return taken_in(receipt)


def to_the_shelf(code, quantity):
    """The storekeeper moves checked goods from where they wait to the shelf the till and the shops sell from."""
    line = {"item_code": code, "qty": quantity, "s_warehouse": RECEIVING, "t_warehouse": "Stores - CB"}
    with as_the("storekeeper"):
        return submitted(frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Transfer", "company": SHOP, "items": [line]}))


def to_the_shelf_as_led(receipt):
    """The same move by the store app's one button on the submitted receipt: the form it opens is saved as it is filled in."""
    from cetech_commerce_bridge.guided import checking, requests

    with as_the("storekeeper"):
        said = requests.banner("Purchase Receipt", receipt.name)["task"]["title"]
        move = submitted(checking.to_the_shelf(receipt.name))
        after = requests.banner("Stock Entry", move.name)["task"]
    return said, move, " ".join(str(after.get(words) or "") for words in ("title", "why"))


def billed(*receipts):
    """The accounts person books the supplier's bill from the receipts."""
    from erpnext.stock.doctype.purchase_receipt.purchase_receipt import make_purchase_invoice

    with as_the("accounts"):
        bill = None
        for receipt in receipts:
            bill = make_purchase_invoice(receipt.name, bill)
        bill.update({"bill_no": f"J-{frappe.generate_hash(length=8)}", "bill_date": today()})
        return submitted(bill)


def sent_back(receipt, bill, pieces):
    """Damaged pieces go back to the supplier: the storekeeper's return, and the accounts person's debit note for them."""
    from erpnext.controllers.sales_and_purchase_return import make_return_doc

    back = returned(receipt, pieces)
    with as_the("accounts"):
        note = make_return_doc("Purchase Invoice", bill.name)
        note.set("items", [line for line in note.items if line.purchase_receipt == receipt.name])
        note.items[0].qty = -pieces
        note.update({"bill_no": f"J-{frappe.generate_hash(length=8)}", "bill_date": today()})
        submitted(note)
    return back, note


def returned(receipt, pieces):
    """The storekeeper sends damaged pieces of a receipt back to the supplier. The order then waits for them again."""
    from erpnext.controllers.sales_and_purchase_return import make_return_doc

    with as_the("storekeeper"):
        back = make_return_doc("Purchase Receipt", receipt.name)
        back.items[0].update({"qty": 0, "received_qty": -pieces, "rejected_qty": -pieces})
        return submitted(back)


@journey
@orders_and_receipts_first()
def goods_are_bought_for_a_request():
    """Shop staff ask for goods we have none of. Two suppliers are asked, the cheaper gets the order, and the goods
    come in two parts, two of them damaged. What waits to be checked is not sold. The bill, the books and the request."""
    from erpnext.buying.doctype.supplier_quotation.supplier_quotation import make_purchase_order

    code, on_sale = "J-KETTLE", sku("J-KETTLE")
    send_products()
    empty(code)
    send_stock()
    open_shift()
    check((shelf(code), medusa.on_offer(on_sale)) == (0, 0), "we have none: none on the shelf, none on offer")

    request = asked_for(code, 20)
    check(request.status == "Pending", "shop staff ask for 20: a Material Request that waits for the buyer", request.status)
    asked = quotation_request(request)
    told = refused_to("buyer", asked.submit)
    check("Permission" in told, "the buyer writes the Request for Quotation, and may not send it: that takes the role Purchase Manager", told[:90])
    with as_the("buying_manager"):
        asked.reload()
        asked.submit()
        keep()
    offers = [quoted(asked, supplier, price) for supplier, price in zip(SUPPLIERS, (52, 50), strict=True)]
    cheaper = min(offers, key=lambda offer: flt(offer.grand_total))
    check([flt(offer.grand_total) for offer in offers] == [1040, 1000], "two suppliers answer: 20 at 52 and 20 at 50")
    with as_the("buyer"):
        order = make_purchase_order(cheaper.name)
    order = order_sent(order)
    sums = (order.supplier, flt(order.total), flt(order.grand_total))
    check(sums == (SUPPLIERS[1], 1000, 1200), "the order goes to the cheaper one: 1,000 and 200 of tax we claim back", sums)
    request.reload()
    check((request.status, flt(request.per_ordered)) == ("Ordered", 100), "the request says Ordered", request.status)

    first = arrived(order, 10, damaged=2)
    told = refused_to("storekeeper", first.submit)
    check("Quality Inspection" in told, "ten arrive, two of them broken: without the check of the goods the receipt is refused", told[:90])
    inspected(first)
    taken_in(first)
    places = (shelf(code, RECEIVING), shelf(code, DAMAGED), shelf(code))
    check(places == (8, 2, 0), "checked and taken in: eight wait, two are put aside as damaged, none on the shelf yet", places)
    signs = tuple(frappe.db.get_value("Warehouse", place, ["warehouse_type", "is_rejected_warehouse"]) for place in (RECEIVING, DAMAGED))
    check(signs == (("Receiving", 0), (None, 1)), "ERPNext can tell both places from a shelf without reading a name: where goods wait is of the Warehouse Type Receiving, and where the damaged ones lie is a rejected warehouse", signs)
    told_to = frappe.get_all("Email Queue Recipient", filters={"parent": ("in", emails_about(request))}, pluck="recipient")
    check(told_to == [login("sales")], "ERPNext writes to the person who asked that goods have come", told_to)
    send_stock()
    check(medusa.on_offer(on_sale) == 0, "goods that wait are not on offer online", medusa.on_offer(on_sale))
    told = refused_to("cashier", lambda: till_sale({code: 1}, {"Cash": 150}))
    check("needed" in told or "stock" in told.lower(), "and the till cannot sell them", told[:120])
    to_the_shelf(code, 8)
    send_stock()
    places = (shelf(code, RECEIVING), shelf(code), medusa.on_offer(on_sale))
    check(places == (0, 8, 6), "moved to the shelf: eight to sell at the till, six on offer online with two kept back", places)
    order.reload()
    check((order.status, flt(order.per_received)) == ("To Receive and Bill", 50), "the order shows that half is still to come", order.per_received)

    second = received(order, 10)
    to_the_shelf(code, 10)
    send_stock()
    order.reload()
    seen = (flt(order.per_received), shelf(code), medusa.on_offer(on_sale))
    check(seen == (100, 18, 16), "the second ten arrive whole: the order is received, 18 on the shelf, 16 on offer", seen)
    bill = billed(first, second)
    check(flt(bill.grand_total) == flt(order.grand_total), "the bill made from the two receipts is the order's amount, 1,200", bill.grand_total)
    order.reload()
    request.reload()
    seen = (order.status, request.status, flt(request.per_received))
    check(seen == ("Completed", "Partially Received", 90), "the order is Completed; the request stays Partially Received, 18 of 20", seen)
    owed = books(first, second, bill)
    check(owed.get("Stock Received But Not Billed") == 100, "the bill asks for the two broken ones too: 100 is left between receipt and bill", owed)

    back, note = sent_back(first, bill, 2)
    owed = books(first, second, bill, back, note)
    right = {"Stock In Hand": 900, "Creditors": -1080, "Input VAT Recoverable": 135, "Input NHIL Recoverable": 22.5, "Input GETFund Recoverable": 22.5}
    check(owed == right, "the two go back with a debit note: 18 in stock at 50, the supplier is owed 1,080, nothing is left over", owed)
    order.reload()
    seen = (shelf(code, DAMAGED), order.status, flt(order.per_received))
    check(seen == (0, "To Receive", 90), "nothing damaged is left with us, and the order waits again for two", seen)
    with as_the("buyer"):
        order.update_status("Closed")
        keep()
    waits = flt(frappe.db.get_value("Bin", {"item_code": code, "warehouse": "Stores - CB"}, "ordered_qty"))
    check((order.status, waits) == ("Closed", 0), "the buyer closes the order: nothing more is expected", (order.status, waits))


@journey
def bought_at_the_market_for_cash():
    """With the rule that a bill needs an order and a receipt, a cash purchase is still booked: one bill for the
    market supplier that takes the goods in and is paid from the cash box."""
    code, before = "J-SOAP", buying_rule()
    with orders_and_receipts_first():
        told = refused_to("accounts", lambda: submitted(cash_bill(SUPPLIERS[0], code, 12, 4)))
        check("Purchase Order Required" in told, "an ordinary supplier's bill without an order is refused", told[:60])
        told = refused_to("storekeeper", lambda: submitted(receipt_without_order(MARKET, code, 12, 4)))
        check("Purchase Order" in told, "a receipt without an order is refused for every supplier, the market too", told[:60])
        told = refused_to("buyer", lambda: submitted(cash_bill(MARKET, code, 12, 4)))
        check("Permission" in told, "the buyer may not book a bill: the accounts person does", told[:90])
        on_shelf, in_cash = shelf(code), cash()
        with as_the("accounts"):
            bill = submitted(cash_bill(MARKET, code, 12, 4))
        seen = (shelf(code) - on_shelf, cash() - in_cash, bill.status, flt(bill.outstanding_amount))
        check(seen == (12, -48, "Paid", 0), "the market supplier's bill: twelve more on the shelf, 48 less in cash, nothing owed", seen)
        check(books(bill) == {"Stock In Hand": 48, cash_account().removesuffix(" - CB"): -48}, "in the books: stock for cash", books(bill))
    check(buying_rule() == before, "the rule is as it was before", before)


def cash_account():
    from erpnext.accounts.doctype.sales_invoice.sales_invoice import get_bank_cash_account

    return get_bank_cash_account("Cash", SHOP)["account"]


def cash():
    return flt(frappe.db.sql("select sum(debit - credit) from `tabGL Entry` where account = %s and is_cancelled = 0", cash_account())[0][0])


def cash_bill(supplier, code, quantity, price):
    """A supplier's bill that takes the goods onto the shelf and is paid from the cash box at once. Not saved yet."""
    bill = frappe.new_doc("Purchase Invoice")
    bill.update({"company": SHOP, "supplier": supplier, "update_stock": 1, "set_warehouse": "Stores - CB"})
    bill.update({"bill_no": f"J-{frappe.generate_hash(length=8)}", "bill_date": today()})
    bill.append("items", {"item_code": code, "qty": quantity, "rate": price, "warehouse": "Stores - CB"})
    bill.update({"is_paid": 1, "mode_of_payment": "Cash", "cash_bank_account": cash_account(), "paid_amount": quantity * price})
    bill.set_missing_values()
    return bill


def receipt_without_order(supplier, code, quantity, price):
    receipt = frappe.new_doc("Purchase Receipt")
    receipt.update({"company": SHOP, "supplier": supplier, "set_warehouse": "Stores - CB"})
    receipt.append("items", {"item_code": code, "qty": quantity, "rate": price, "warehouse": "Stores - CB"})
    receipt.set_missing_values()
    return receipt


@journey
def stock_that_runs_low_asks_for_more():
    """An Item with a re-order level. A sale takes it under the level, and ERPNext's daily look asks for more, once."""
    from erpnext.stock.reorder_item import reorder_item

    code, warehouse, level, more = REORDER
    for name in requests_for(code):  # of an earlier run: while one waits, nothing is asked for again
        frappe.get_doc("Material Request", name).cancel()
    if (missing := level + 2 - shelf(code)) > 0:
        receive(code, missing, cost=3)
    elif missing < 0:
        line = {"item_code": code, "qty": -missing, "s_warehouse": warehouse}
        submitted(frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Issue", "company": SHOP, "items": [line]}))
    keep()
    reorder_item()
    keep()
    check(not requests_for(code), f"{level + 2:g} on the shelf, the level is {level:g}: nothing is asked for")
    open_shift()
    till_sale({code: 3}, {"Cash": 27})
    check(shelf(code) == level - 1 and not requests_for(code), "three sold at the till, one under the level: nothing happens at once")
    reorder_item()
    keep()
    found = requests_for(code)
    if not check(len(found) == 1, "ERPNext's daily look: one Material Request", found):
        return
    request = frappe.get_doc("Material Request", found[0])
    seen = (request.material_request_type, request.company, request.docstatus, [(line.item_code, line.qty, line.warehouse) for line in request.items])
    check(seen == ("Purchase", SHOP, 1, [(code, more, warehouse)]), f"to buy {more:g} for the shelf, already submitted", seen)
    with as_the("buyer"):
        listed = frappe.get_list("Material Request", filters={"status": "Pending", "material_request_type": "Purchase"}, pluck="name", limit=0)
    check(request.name in listed, "the buyer finds it among the requests that wait")
    reorder_item()
    keep()
    check(requests_for(code) == found, "the next day's look asks for nothing more: what is asked for counts as coming")


def requests_for(code):
    """The submitted Material Requests for these goods that still wait."""
    waiting = {"docstatus": 1, "status": ("not in", ("Stopped", "Cancelled", "Received"))}
    names = frappe.get_all("Material Request Item", filters={"item_code": code, "docstatus": 1}, pluck="parent")
    return sorted(frappe.get_all("Material Request", filters={"name": ("in", names), **waiting}, pluck="name"))


@journey
@orders_and_receipts_first()
def a_carton_is_twelve_packs():
    """Toothbrushes: bought by the carton of 72, sold by the piece and by the pack of 6. Stock is kept in pieces."""
    from erpnext.selling.page.point_of_sale import point_of_sale

    code = "J-BRUSH"
    before = shelf(code)
    order = ordered_from(SUPPLIERS[0], code, 2, 360)
    line = order.items[0]
    seen = (line.uom, flt(line.stock_qty), flt(line.stock_uom_rate))
    check(seen == ("Carton", 144, 5), "an order for 2 is in cartons by itself: 144 pieces at 5.00 a piece", seen)
    told = refused_to("storekeeper", lambda: arrived_in_pieces(order, 139, damaged=5))
    check("UOM must be equal to" in told, "part of a carton comes broken: a receipt in pieces is refused for an order in cartons, which counts whole cartons only", told[:70])
    receipt = received(order, 2)
    seen = (shelf(code, RECEIVING), flt(receipt.items[0].valuation_rate), books(receipt).get("Stock In Hand"))
    check(seen == (144, 5, 720), "two cartons received: 144 pieces in stock, worth 5.00 each, 720 in the books", seen)
    said, move, after = to_the_shelf_as_led(receipt)
    seen = (said, [(flt(line.qty), line.uom, flt(line.transfer_qty), line.s_warehouse, line.t_warehouse) for line in move.items], shelf(code) - before)
    right = ("Next: check the goods, then put them on the shelf", [(2, "Carton", 144, RECEIVING, "Stores - CB")], 144)
    check(seen == right, "the receipt leads the storekeeper to the shelf: one press fills in both cartons, 144 pieces, from where they wait to the shop's Stores", seen)
    check("The till can sell" in after, "the move ends by saying that the till can sell them now", after)
    open_shift()
    with as_the("cashier"):
        scans = {unit: point_of_sale.get_items(0, 20, PRICES, "All Item Groups", till(), barcode)["items"] for unit, barcode in barcodes(code).items()}
    seen = {unit: [(row["uom"], flt(row["price_list_rate"])) for row in rows] for unit, rows in scans.items()}
    check(seen == {"Piece": [("Piece", 8)], "Pack": [("Pack", 45)]}, "the piece's barcode finds a piece at 8.00, the pack's own barcode a pack at 45.00", seen)
    pack = till_sale({code: (1, "Pack")}, {"Cash": 45})
    piece = till_sale({code: 1}, {"Cash": 8})
    seen = (flt(pack.grand_total), flt(pack.items[0].stock_qty), flt(piece.grand_total), shelf(code) - before)
    check(seen == (45, 6, 8, 144 - 6 - 1), "a pack sold for 45.00 takes six pieces, a piece for 8.00 takes one: 137 more than before", seen)
    carton = till_sale({code: (1, "Carton")}, {"Cash": 576})
    seen = (flt(carton.grand_total), shelf(code) - before)
    check(seen == (576, 65), "a carton has no price of its own: the till asks 72 piece prices, 576.00. Give each unit sold its own price", seen)
    told = refused_to("cashier", lambda: till_sale({code: (1, "Pallet")}, {"Cash": 1}))
    check("conversion factor" in told, "a unit the Item's table of units does not name cannot be sold", told[:70])


def arrived_in_pieces(order, quantity, damaged):
    """The storekeeper tries to write down what came for an order piece by piece, in the unit the stock is kept in."""
    from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

    receipt = make_purchase_receipt(order.name)
    receipt.update({"set_warehouse": RECEIVING, "rejected_warehouse": DAMAGED})
    line = receipt.items[0]
    pieces = {"uom": line.stock_uom, "conversion_factor": 1, "received_qty": quantity + damaged, "qty": quantity, "rejected_qty": damaged}
    line.update({**pieces, "warehouse": RECEIVING, "rejected_warehouse": DAMAGED})
    receipt.insert()


def barcodes(code):
    return {row.uom: row.barcode for row in frappe.get_all("Item Barcode", filters={"parent": code}, fields=["uom", "barcode"])}


@journey
@orders_and_receipts_first()
def the_price_follows_the_landed_cost():
    """Cost, plus 30%, plus 20% tax (PIM D71). The cost is what the goods cost on our shelf: freight and duty count."""
    from cetech_pim.itemproduct_pricing import engine

    code = "J-RICE"
    prices_follow_purchases(True)
    try:
        receipt = received(ordered_from(SUPPLIERS[0], code, 10, 40), 10)
        check(price(code) == 62.4, "ten bought at 40.00: the price is 62.40, cost and 30% and 20% tax", price(code))
        told = refused_to("storekeeper", lambda: landed_cost(receipt, Freight=60))
        check("Permission" in told, "the storekeeper may not add freight and duty: that takes the role Stock Manager", told[:90])
        with as_the("accounts"):
            landed_cost(receipt, **{"Freight": 60, "Import duty": 40})
        check(price(code) == 78, "freight 60 and duty 40 on ten pieces make each cost 50.00: the price is 78.00", price(code))
        with as_the("buying_manager"):
            floor = next(row for row in engine.item_floors(code)["floors"] if row.price_list == PRICES)
        parts = (flt(floor.landed_cost), flt(floor.margin_amount), flt(floor.vat_amount), flt(floor.floor_price), floor.cost_basis)
        check(parts == (50, 15, 13, 78, "Latest purchase"), "the head of buying sees the parts: cost 50.00, markup 15.00, tax 13.00", floor.working)
        with as_the("accounts"):
            landed_cost(receipt, Clearing=50)
        check(price(code) == 85.8, "a second voucher, 50 for clearing: each costs 55.00 and the price is 85.80", price(code))
        kept = frappe.get_all("Price History", filters={"item_code": code, "kind": "Price"}, fields=["old_value", "new_value"], order_by="creation desc", limit=3)
        seen = [flt(row.new_value) for row in reversed(kept)]
        check(seen == [62.4, 78, 85.8], "Price History keeps every one of the three prices", seen)
        worth = flt(frappe.db.get_value("Bin", {"item_code": code, "warehouse": RECEIVING}, "valuation_rate"))
        check(worth == 55, "and the stock is worth 55.00 a piece in the books", worth)
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        prices_follow_purchases(False)
    to_the_shelf(code, 10)
    switches = (engine.settings().cost_source, frappe.db.get_value(engine.POLICY, {"company": SHOP, "enabled": 1}, "apply_floor") or "")
    check(switches == (engine.TYPED_COST, ""), "both switches are off again: no price moves by itself", switches)


def prices_follow_purchases(on):
    """The two switches of ItemProduct Pricing: the cost is what the goods were bought for, and the shop's policy keeps
    each price at the worked-out one. The policy itself is made by cost_prices.py when the site is prepared."""
    from cetech_pim.itemproduct_pricing import engine

    def switch(doc, field, value):
        doc.set(field, value)
        doc.save()
        frappe.clear_document_cache(doc.doctype, doc.name)

    settings = frappe.get_doc(engine.SETTINGS)
    policy = frappe.get_doc(engine.POLICY, {"company": SHOP, "enabled": 1})
    if on:
        switch(settings, "cost_source", engine.PURCHASE_COST)
        switch(policy, "apply_floor", engine.APPLY_AND_FOLLOW)
    else:
        switch(policy, "apply_floor", "")
        switch(settings, "cost_source", engine.TYPED_COST)
    keep()


def price(code):
    return flt(frappe.db.get_value("Item Price", {"item_code": code, "price_list": PRICES, "selling": 1}, "price_list_rate"))


def landed_cost(receipt, **costs):
    """A Landed Cost Voucher on one receipt: each cost is spread over its pieces by their number."""
    voucher = frappe.new_doc("Landed Cost Voucher")
    voucher.update({"company": SHOP, "posting_date": today(), "distribute_charges_based_on": "Qty"})
    voucher.append("purchase_receipts", {"receipt_document_type": receipt.doctype, "receipt_document": receipt.name, "supplier": receipt.supplier, "grand_total": receipt.grand_total})
    for what, amount in costs.items():
        voucher.append("taxes", {"description": what, "expense_account": "Expenses Included In Valuation - CB", "amount": amount})
    voucher.get_items_from_purchase_receipts()
    return submitted(voucher)


# What customers ask for
# ----------------------


ASK = "Bridge Customer Request"
ON_A_REQUEST, ARRIVED, TOLD = "On a Material Request", "Arrived, tell the customer", "Customer told"
WAITS_FOR_PRODUCT, CLOSED = "Waits for the product to be added", "Closed without goods"


def asks(**values):
    """A sales person writes down what a customer asked for and could not get. The request, as it then stands."""
    asked = {"doctype": ASK, "customer_name": "Ama Test", "phone": "0200000000", "company": SHOP, "warehouse": "Stores - CB"}
    with as_the("sales"):
        name = frappe.get_doc({**asked, **values}).insert().name
        keep()
    return frappe.get_doc(ASK, name)


def stands(request):
    return frappe.db.get_value(ASK, request.name, "status")


def asked_on(name):
    """What a Material Request asks for, row by row, and whether it is still a draft."""
    rows = frappe.get_all("Material Request Item", filters={"parent": name}, fields=["item_code", "stock_qty", "warehouse"], order_by="idx")
    return frappe.db.get_value("Material Request", name, "docstatus") == 0, [(row.item_code, flt(row.stock_qty)) for row in rows]


def round_of_the_minute():
    """What the scheduler does every minute for goods that came in. The requests it marked as arrived."""
    from cetech_commerce_bridge import customer_requests

    marked = customer_requests.look_at_arrivals()
    keep()
    return marked


def to_tell(name="sales"):
    """How many customers Orders and Shops shows this person under Customers to tell."""
    from cetech_commerce_bridge import simple

    with as_the(name):
        groups = simple.home()["groups"]
    return next((group["count"] for group in groups if group["key"] == "tell"), 0)  # the line is not shown for none


def nothing_is_coming(code):
    """An earlier run that stopped half-way left requests, Material Requests or orders for these goods. They are
    closed, so that nothing counts as asked for or on its way, and none are left on the shelf."""
    from cetech_commerce_bridge import customer_requests

    waiting = {"item": code, "status": ("not in", (TOLD, CLOSED))}
    for name in frappe.get_all(ASK, filters=waiting, pluck="name"):
        customer_requests.close_without_goods(name, "Left by an earlier run of the journeys")
    for name in requests_for(code):
        request = frappe.get_doc("Material Request", name)
        if request.status in ("Pending", "Partially Ordered"):
            request.update_status("Stopped")
    lines = frappe.get_all("Purchase Order Item", filters={"item_code": code, "docstatus": 1}, pluck="parent")
    for name in frappe.get_all("Purchase Order", filters={"name": ("in", lines), "status": ("like", "To %")}, pluck="name"):
        frappe.get_doc("Purchase Order", name).update_status("Closed")
    keep()
    empty(code)


def ordered_for(request, supplier, price):
    """The buyer makes a Purchase Order from a Material Request, for the one supplier, and sends it."""
    from erpnext.stock.doctype.material_request.material_request import make_purchase_order

    with as_the("buyer"):
        order = make_purchase_order(request.name)
        order.supplier = supplier
        for line in order.items:
            line.rate = price
    return order_sent(order)


@journey
@orders_and_receipts_first()
def a_customer_asks_for_goods_we_have_none_of():
    """Two customers ask for kettles, which we sell and have none of. Their requests share one draft Material
    Request; one of the two changes his mind. The buyer orders, one kettle comes broken, and the customer is told
    only when all of hers stand on the shelf of the shop she wants them at."""
    from cetech_commerce_bridge import customer_requests

    code = "J-KETTLE"
    nothing_is_coming(code)
    first = asks(item=code, quantity=3)
    draft_, rows = asked_on(first.material_request)
    seen = (first.status, draft_, rows)
    check(seen == (ON_A_REQUEST, True, [(code, 3)]), "a sales person writes down that a customer wants three kettles: On a Material Request, a draft for three", seen)
    with as_the("sales"):
        free = {row["warehouse"]: row["pieces"] for row in customer_requests.where_is_it(code, SHOP)}
    check(set(free.values()) == {0} and "Stores - CB" in free, "the form says where they are free to sell: in none of the company's shops and stores", free)
    second = asks(item=code, quantity=2, customer_name="Kofi Test", phone=None, email="kofi@example.test")
    seen = (second.material_request == first.material_request, asked_on(first.material_request)[1])
    check(seen == (True, [(code, 5)]), "a second customer wants two: the same draft now asks for five", seen)
    told = refused_to("sales", lambda: customer_requests.close_without_goods(second.name, " "))
    check("why" in told, "to close a request without saying why is refused", told[:70])
    with as_the("sales"):
        said = customer_requests.close_without_goods(second.name, "He bought one elsewhere")["said"]
        keep()
    seen = (stands(second), asked_on(first.material_request)[1])
    check(seen == (CLOSED, [(code, 3)]), "he no longer wants them: closed with the reason, and his two are off the draft", said)

    with as_the("buyer"):
        drafts = frappe.get_list("Material Request", filters={"docstatus": 0, "material_request_type": "Purchase", "company": SHOP}, pluck="name", limit=0)
        request = frappe.get_doc("Material Request", first.material_request)
        request.submit()
        keep()
    check(request.name in drafts and request.status == "Pending", "the buyer finds the draft among the Material Requests, checks it and submits it", request.status)
    third = asks(item=code, quantity=1, customer_name="Esi Test")
    other = third.material_request
    seen = (other != request.name, asked_on(other), asked_on(request.name))
    check(seen == (True, (True, [(code, 1)]), (False, [(code, 3)])), "a customer who asks after that starts a new draft: the submitted request is not changed", seen)
    with as_the("sales"):
        said = customer_requests.close_without_goods(third.name, "Written down twice")["said"]
        keep()
    check(not frappe.db.exists("Material Request", other), "that request is closed again: its draft held nothing else, and is gone", said)

    order = ordered_for(request, SUPPLIERS[0], 50)
    request.reload()
    check((request.status, flt(order.total)) == ("Ordered", 150), "the buyer orders three from a supplier: the Material Request says Ordered", request.status)
    before = to_tell()
    part_one = received(order, 3, damaged=1)
    seen = (round_of_the_minute(), stands(first), shelf(code, RECEIVING), shelf(code, DAMAGED))
    check(seen == ([], ON_A_REQUEST, 2, 1), "three arrive, one of them broken: two wait to be moved to the shop, and nobody is told", seen)
    to_the_shelf(code, 2)
    seen = (round_of_the_minute(), stands(first), shelf(code))
    check(seen == ([], ON_A_REQUEST, 2), "two on the shop's shelf are too few for a customer who wants three: still nobody is told", seen)
    order.reload()
    waits = (order.status, flt(order.per_received))
    returned(part_one, 1)
    order.reload()
    seen = (waits, (order.status, flt(order.per_received, 0)), shelf(code, DAMAGED))
    check(seen == (("To Bill", 100), ("To Receive and Bill", 67), 0), "ERPNext counts the broken one as received. Only when the storekeeper sends it back does the order wait for one again", seen)
    received(order, 1)
    to_the_shelf(code, 1)
    seen = (round_of_the_minute(), stands(first), to_tell() - before)
    check(seen == ([first.name], ARRIVED, 1), "the supplier brings another: within the minute the request says Arrived, and Orders and Shops shows one more customer to tell", seen)
    with as_the("sales"):
        customer_requests.customer_told(first.name)
        keep()
    first.reload()
    seen = (first.status, first.told_by, bool(first.told_on), to_tell() - before)
    check(seen == (TOLD, login("sales"), True, 0), "the sales person tells her and presses Customer Told: the request keeps who and when", seen)
    told = refused_to("sales", lambda: customer_requests.customer_told(first.name))
    check("goods are here" in told, "Customer Told a second time is refused", told[:90])
    open_shift()
    sale = till_sale({code: 3}, {"Cash": 450})
    order.reload()
    seen = (sale.status, shelf(code), order.status)
    check(seen == ("Paid", 0, "To Bill"), "she comes and buys the three at the till: none are left, and the order is received in full", seen)


# One product, from a customer's request to the hand-over
# -------------------------------------------------------


WALK = {}  # the one product that is walked: what each of its journeys leaves for the next, in this run
TRIED = set()


def walk(*before):
    """A journey of the one product. It takes up the product as the journeys before it left it. In a run of them
    all that is one product from the request to the hand-over; run alone, it walks those before it first."""

    def with_those_before(function):
        @wraps(function)
        def walked():
            for earlier in before:
                if earlier.__name__ in TRIED and earlier.__name__ not in WALK:
                    raise RuntimeError(f"this journey takes up the product of {earlier.__name__}, which did not get through")
                if earlier.__name__ not in WALK:
                    print(f"  first: {earlier.__name__.replace('_', ' ')}", flush=True)
                    earlier()
            TRIED.add(function.__name__)
            function()
            WALK[function.__name__] = True

        return walked

    return with_those_before


# PIM Settings with which the PIM makes the ERPNext Item of a new product, for Editors too.
PIM_MAKES_ITEMS = {"make_erp_items": 1, "editors_make_erp_items": 1, "new_item_group": "Products", "new_item_stock_uom": "Nos"}


@contextmanager
def a_pim_manager_sets(**asked):
    """PIM Settings as a PIM Manager sets them for what follows. Afterwards they are as they were."""
    was = {field: frappe.db.get_single_value("PIM Settings", field, cache=False) for field in asked}
    with as_the("manager"):
        pim_settings(asked)
    try:
        yield
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        pim_settings(was)


def pim_settings(values):
    settings = frappe.get_doc("PIM Settings")
    settings.update(values)
    settings.save()
    keep()


# PIM Settings with which the PIM also writes a pack's number of pieces to the units of an Item it made (D77).
PIM_WRITES_UNITS = {**PIM_MAKES_ITEMS, "write_item_units": 1}


def units_of(code):
    """The Item's table of units as ERPNext holds it: {unit: how many of the stock unit}."""
    rows = frappe.get_all("UOM Conversion Detail", filters={"parent": code, "parenttype": "Item"}, fields=["uom", "conversion_factor"])
    return {row.uom: flt(row.conversion_factor) for row in rows}


def ordered_by_the(unit, code, quantity, price):
    """A Purchase Order for goods counted in a unit the buyer names, such as two cartons."""
    order = frappe.get_doc({"doctype": "Purchase Order", "company": SHOP, "supplier": SUPPLIERS[0]})
    order.append("items", {"item_code": code, "qty": quantity, "uom": unit, "rate": price, "warehouse": "Stores - CB"})
    return order_sent(order)


@journey
@orders_and_receipts_first()
def the_pim_tells_erpnext_how_many_are_in_a_carton():
    """An Editor adds candles, the PIM makes their stock item, and she says they also come in a Carton of 24. With the
    box in PIM Settings unticked, ERPNext hears nothing of it. A PIM Manager ticks The PIM Also Writes the Units of
    Its Items: the carton is on the stock item, a buyer orders two cartons, and 48 candles come in. A number
    ERPNext already holds is never changed, and a unit it does not have is never made."""
    from cetech_pim.services import simple

    title = f"Journeys candles {frappe.generate_hash(length=5)}"
    boxes = {"primary_category": "j_tools", "no_manufacturer_model": 1, "owning_business": SHOP}
    words = {"short_description": "Plain white candles.", "long_description": "Each burns for eight hours."}
    with a_pim_manager_sets(**PIM_MAKES_ITEMS):
        with as_the("editor"):
            product = simple.add_product(title, "j_tool")["name"]
            simple.save(product, {"product": boxes, "text": words, "details": {"j_material": "Wax"}})
            simple.add_versions(product, [{"values": {}, "erp_item": "", "label": ""}], "1 piece")
            added = simple.add_pack(product, "Carton of 24", 24, pack_unit="Carton")
            keep()
            page = simple.product(product).get("item_units")
    code = frappe.db.get_value("PIM SKU", {"product_model": product}, "erp_item")
    seen = (added["added"], added["failed"], units_of(code), page)
    check(seen == (1, [], {"Nos": 1}, None), "an Editor adds candles, the PIM makes their stock item, and she adds a Carton of 24. The box for units is unticked, as everywhere today: the pack is kept in the PIM, ERPNext's stock item knows only single pieces, and the page says nothing of it", seen)
    told = refused_to("buyer", lambda: ordered_by_the("Carton", code, 2, 240))
    check("conversion factor" in told.lower(), "a buyer cannot order these candles by the carton: ERPNext does not know how many are in one", told[:110])

    told = refused_to("editor", lambda: pim_settings(PIM_WRITES_UNITS))
    check(bool(told), "an Editor may not tick the box herself", told[:80])
    with a_pim_manager_sets(**PIM_WRITES_UNITS):
        with as_the("reviewer"):
            page = simple.product(product)["item_units"]
        told = refused_to("reviewer", lambda: simple.tell_item_units(product))
        seen = (len(page["lines"]), "does not know yet that one Carton is 24 Nos" in page["lines"][0], "A PIM Manager can tell ERPNext" in page["lines"][-1], page["can_tell"], "Only a PIM Manager" in told, units_of(code))
        check(seen == (2, True, True, False, True, {"Nos": 1}), "a PIM Manager ticks The PIM Also Writes the Units of Its Items. The pack was saved before, so nothing is written yet: the product's page says that ERPNext does not know the carton, and a Reviewer, who may not have the PIM make stock items, is told whom to ask", (page["lines"], told[:60]))
        with as_the("editor"):
            page = simple.tell_item_units(product).get("item_units")
            keep()
        said = [words for words in frappe.get_all("Comment", filters={"reference_doctype": "Item", "reference_name": code, "comment_type": "Info"}, pluck="content") if "PIM" in words]
        seen = (units_of(code), page, ["one Carton is 24 Nos" in frappe.utils.strip_html(words) for words in said])
        check(seen == ({"Nos": 1, "Carton": 24}, {"lines": [], "can_tell": False}, [True]), "the Editor presses Tell ERPNext about these packs: the stock item now says that one Carton is 24, a line on it says where that came from, and the page has nothing left to say", seen)

        with as_the("editor"):
            pallet = simple.add_pack(product, "Pallet of 480", 480, pack_unit="Pallet")
            again = simple.add_pack(product, "Small carton of 12", 12, pack_unit="Carton")
            keep()
        seen = (pallet["added"], again["added"], ["already sold as Carton of 24" in row["message"] for row in again["failed"]], units_of(code))
        check(seen == (1, 0, [True], {"Nos": 1, "Carton": 24, "Pallet": 480}), "with the box ticked, the Pallet of 480 she adds next is on the stock item as soon as it is saved. A second carton with another number is refused: ERPNext keeps one number for one unit of a stock item", (seen, [row["message"][:110] for row in again["failed"]]))

        # Whoever looks after stock items in ERPNext wrote a number of their own on this one.
        item = frappe.get_doc("Item", code)
        item.append("uoms", {"uom": "Box", "conversion_factor": 10})
        item.save()
        keep()
        with as_the("editor"):
            box = simple.add_pack(product, "Box of 12", 12, pack_unit="Box")
            drum = simple.add_pack(product, "Drum of 6", 6, pack_unit="Drum")
            keep()
            page = simple.product(product)["item_units"]
        lines = sorted(page["lines"])
        seen = (box["added"], drum["added"], units_of(code).get("Box"), "Drum" in units_of(code), frappe.db.exists("UOM", "Drum"), len(lines), "ERPNext says one Box is 10 Nos, and this pack has 12. The PIM changed nothing in ERPNext" in lines[0], "ERPNext has no unit called Drum" in lines[1], page["can_tell"])
        check(seen == (1, 1, 10, False, None, 2, True, True, False), "ERPNext already says that a Box of these is 10. Her Box of 12 is kept in the PIM and ERPNext's number is left alone: the page says both numbers and who decides. ERPNext has no unit Drum, and the PIM makes none: the page names it and says who adds it", lines)

        order = ordered_by_the("Carton", code, 2, 240)
        line = order.items[0]
        receipt = received(order, 2)
        seen = ((line.uom, flt(line.conversion_factor), flt(line.stock_qty), flt(line.stock_uom_rate)), flt(receipt.items[0].stock_qty), shelf(code, RECEIVING))
        check(seen == (("Carton", 24, 48, 10), 48, 48), "now the buyer orders two cartons at 240.00 each: ERPNext counts 48 candles at 10.00 a piece, and 48 come into Goods Received, To Check", seen)
    seen = (frappe.db.get_single_value("PIM Settings", "write_item_units", cache=False), units_of(code))
    check(seen == (0, {"Nos": 1, "Carton": 24, "Pallet": 480, "Box": 10}), "the box is unticked again, as everywhere today. What was written stays on the stock item: the PIM takes nothing back", seen)


@journey
@walk()
def a_customer_asks_for_a_product_new_to_us():
    """Two customers ask for a lantern we have never sold, in the same words. An Editor finds the words on My Work
    and adds one product for both, the PIM makes its stock item, and both requests join a Material Request by
    themselves. The buyer takes three more for the shelf, the goods are bought at the market for cash, and the
    customer is told. Needs the PIM and the store app of 27 December 2026 (D81 point 17)."""
    from cetech_commerce_bridge import customer_requests, new_products
    from cetech_pim import api
    from cetech_pim.services import asked_for, details_done, simple
    from cetech_pim.services import till as till_question

    title = f"Journeys lantern {frappe.generate_hash(length=5)}"
    words = f"A solar lantern that also charges a phone, {title[-5:]}"
    request = asks(asked_for=words, quantity=2, customer_name="Abena Test")
    second = asks(asked_for="  " + words.upper(), quantity=1, customer_name="Yaw Test", phone="0200000001")
    seen = (request.status, request.material_request, second.status)
    check(seen == (WAITS_FOR_PRODUCT, None, WAITS_FOR_PRODUCT), "two customers ask for a lantern we have never sold: written down in their words, both requests wait for the product to be added", seen)
    told = refused_to("sales", lambda: simple.add_product(title, "j_tool"))
    check("may not add products" in told, "the sales person may not add the product herself", told[:80])

    had = frappe.db.count("PIM Product Model")
    with as_the("editor"):
        listed = [row for row in asked_for.waiting() if row["words"] == words]
        product = simple.add_product(title, "j_tool", asked=request.name)["name"]
        left = [row for row in asked_for.waiting() if row["words"] == words]
        again = simple.add_product(title.upper().replace(" ", "-"), "j_tool")
        keep()
    line = f"{listed[0]['line']} {listed[0].get('mark') or ''}" if listed else ""
    seen = ([row["key"] for row in listed], "2 customers want 3 in all" in line, "Abena" in line, left, asked_for.of_product(product)["state"])
    check(seen == ([request.name], True, False, [], "needs_item"), "My Work of the Editor shows the words once, for both customers and with nobody's name. The product is made for them: it leaves the list, and its page says that they wait for its stock item", (line, seen))
    seen = (again["name"], [(row["product"], row["why"]) for row in again["twins"]], frappe.db.count("PIM Product Model") - had)
    check(seen == (None, [(product, "Same name")], 1), "an Editor adds it from its name and its kind. Typed again in capitals and with hyphens, the first one is shown and nothing is made", seen)
    told = refused_to("editor", lambda: simple.add_product(title, "j_tool", different=1))
    check("already a product called" in told, "and Mine is a different product does not get the very same name in twice", told[:90])
    words = {"short_description": "A lantern that charges in the sun.", "long_description": "Light for six hours.\nIt charges a phone too."}
    boxes = {"primary_category": "j_tools", "no_manufacturer_model": 1, "owning_business": SHOP}
    with as_the("editor"):
        simple.save(product, {"product": boxes, "text": words, "details": {"j_material": "Plastic"}})
        keep()
    version = [{"values": {}, "erp_item": "", "label": ""}]
    told = refused_to("editor", lambda: simple.add_versions(product, version, "1 piece"))
    check("ask a PIM Manager" in told, "ERPNext has no stock item for it, and the PIM makes none yet: the Editor is told whom to ask", told[:100])
    with a_pim_manager_sets(**PIM_MAKES_ITEMS):
        with as_the("editor"):
            failed = simple.add_versions(product, version, "1 piece")["failed"]
            keep()
    code = frappe.db.get_value("PIM SKU", {"product_model": product}, "erp_item")
    item = frappe.db.get_value("Item", code, ["is_stock_item", "owning_company", "item_group", "stock_uom"]) if code else None
    bare = not frappe.db.exists("Item Price", {"item_code": code}) and not frappe.db.exists("Bin", {"item_code": code, "actual_qty": (">", 0)})
    seen = (failed, code == sku(code), item, bare, frappe.db.get_single_value("PIM Settings", "make_erp_items", cache=False))
    right = ([], True, (1, SHOP, "Products", "Nos"), True, 0)
    check(seen == right, "a PIM Manager lets the PIM make stock items, for Editors too: the Editor's product gets an Item named by its PIM code, with no price and no stock", (code, seen))
    took = new_products.look_at_all()
    request.reload()
    second.reload()
    seen = (took, request.status, second.status, second.material_request == request.material_request, asked_on(request.material_request))
    check(seen == ([request.name, second.name], ON_A_REQUEST, ON_A_REQUEST, True, (True, [(code, 3)])), "within the minute both requests take the new Item by themselves and join one draft Material Request, three pieces on one line: nobody chose anything on a request", seen)

    with as_the("editor"):
        nothing = till_question.read(product)
        did = details_done.press(product)["did"]
        keep()
        answer = till_question.read(product)["rows"][0]
    codes = api.company_skus(item_code=code)
    seen = (nothing, list(codes), codes.get(SHOP) not in (None, code), frappe.db.get_value("PIM Product Model", product, "editorial_state"))
    check(seen == (None, [SHOP], True, "Enrichment"), "the Editor presses General details are done: the shop that owns the goods gets a company SKU of its own, another code than the Item's", did)
    seen = (answer["answer"], [line["key"] for line in answer["missing"]])
    check(seen == (False, ["price", "stock", "barcode"]), "Can the till sell it? Not yet: it says no selling price, no stock, and no barcode to scan", [line["text"] for line in answer["missing"]])

    with as_the("buyer"):
        wanted = frappe.get_doc("Material Request", request.material_request)
        wanted.items[0].qty = 6
        wanted.save()
        wanted.submit()
        keep()
    check(asked_on(wanted.name) == (False, [(code, 6)]), "the buyer makes it six, three of them for the shelf, and submits the Material Request", asked_on(wanted.name))
    with orders_and_receipts_first():
        with as_the("accounts"):
            bill = submitted(cash_bill(MARKET, code, 6, 35))
    wanted.reload()
    seen = (bill.status, shelf(code), wanted.status, customer_requests.coming_pieces(code, SHOP))
    check(seen == ("Paid", 6, "Pending", 6), "bought at the market for cash, one bill that takes the goods in: six on the shelf. A bill cannot name a Material Request, so ERPNext still counts six as asked for", seen)
    with as_the("buyer"):
        wanted.update_status("Stopped")
        keep()
    seen = (wanted.status, customer_requests.coming_pieces(code, SHOP))
    check(seen == ("Stopped", 0), "so the buyer stops the Material Request by hand: nothing more is expected, and the next customer's request is not taken as covered", seen)
    seen = (round_of_the_minute(), stands(request))
    check(seen == ([request.name, second.name], ARRIVED), "the goods went straight onto the shop's shelf: within the minute both requests say Arrived, tell the customer, and the product's page asks for its photos", seen)
    check(asked_for.of_product(product)["state"] == "goods_here", "the same product goes on at Step 1, where its photos are taken", asked_for.of_product(product))
    with as_the("sales"):
        customer_requests.customer_told(request.name)
        customer_requests.customer_told(second.name)
        keep()
    seen = (stands(request), stands(second), asked_for.of_product(product))
    check(seen == (TOLD, TOLD, None), "the sales person tells them both, and presses Customer Told: nobody waits for the product any more", seen)
    WALK.update(product=product, code=code, title=title)


@journey
@walk(a_customer_asks_for_a_product_new_to_us)
def the_till_sells_it_before_the_web():
    """The goods are on the shelf, and the product is far from ready for an online shop. Once it has a price, the
    till sells it, and the page of the product says so."""
    from cetech_pim.services import till as till_question
    from erpnext.selling.page.point_of_sale import point_of_sale

    product, code = WALK["product"], WALK["code"]
    with as_the("editor"):
        answer = till_question.read(product)["rows"][0]
    seen = (answer["answer"], [line["key"] for line in answer["missing"]])
    check(seen == (False, ["price", "barcode"]), "with the goods on the shelf, Can the till sell it? still says no: it has no selling price", seen)
    open_shift()
    with as_the("cashier"):
        found = point_of_sale.get_items(0, 20, PRICES, "All Item Groups", till(), code)["items"]
    seen = [(row["item_code"], flt(row["price_list_rate"])) for row in found]
    check(seen == [(code, 0)], "the cashier finds it by its code, with no price: the till's screen puts no such goods in a sale", seen)
    price = {"doctype": "Item Price", "item_code": code, "price_list": PRICES, "price_list_rate": 60}
    told = refused_to("editor", lambda: frappe.get_doc(price).insert())
    check("Permission" in told or "permission" in told, "an Editor may not set a price", told[:80])
    with as_the("prices"):
        frappe.get_doc(price).insert()
        keep()
    with as_the("editor"):
        answer = till_question.read(product)["rows"][0]
    seen = (answer["answer"], [line["key"] for line in answer["missing"]])
    check(seen == (True, ["barcode"]), "whoever looks after prices puts 60.00 on the till's price list: now it says yes, and that it has no barcode to scan", seen)
    sale = till_sale({code: 2}, {"Cash": 120})
    send_products()
    state = frappe.db.get_value("PIM Product Model", product, "editorial_state")
    seen = (sale.status, flt(sale.grand_total), shelf(code), state, medusa.variant(sku(code)))
    check(seen == ("Paid", 120, 4, "Enrichment", None), "the customer comes for her two: sold at the till for 120.00, while the product is still being written up and no online shop has it", seen)


def a_barcode():
    """A product barcode of thirteen digits nobody else has, with its last digit right."""
    digits = [int(digit) for digit in f"{time.time_ns() % 10**12:012d}"]
    last = (10 - sum(digit * (3 if place % 2 else 1) for place, digit in enumerate(digits)) % 10) % 10
    return "".join(map(str, [*digits, last]))


def a_photo(of):
    """A photo as a phone sends it, uploaded to the record it belongs to."""
    from PIL import Image

    picture = io.BytesIO()
    Image.new("RGB", (64, 48), (200, 160, 40)).save(picture, "PNG")
    file = {"doctype": "File", "file_name": "pack-front.png", "content": picture.getvalue(), "is_private": 1}
    return frappe.get_doc({**file, "attached_to_doctype": of.doctype, "attached_to_name": of.name}).insert().name


def library_prompt(title, use):
    """A prompt a PIM Manager keeps in the library for one use, switched on. Its name."""
    with as_the("manager"):
        name = frappe.db.get_value("PIM AI Prompt", {"title": title})
        prompt = frappe.get_doc("PIM AI Prompt", name) if name else frappe.new_doc("PIM AI Prompt")
        prompt.update({"title": title, "use": use, "enabled": 1, "instructions": "Read the small print on the back as well."})
        prompt.save()
        keep()
    return prompt.name


@journey
@walk(a_customer_asks_for_a_product_new_to_us)
def what_the_pack_says_is_checked_by_a_person():
    """Stage 1 with the AI switched off, as the practice system has it. A prompt of the library is offered for its own
    use only. A photo and the barcode are taken with the goods in hand; what was read is put together, corrected
    by a person and checked by a person. No AI reads anything here."""
    from cetech_pim.services import check_in, check_in_measures, simple, source_text
    from cetech_pim.services.ai import prompts

    product, title = WALK["product"], "Journeys: read a lantern's pack"
    prompt = library_prompt(title, prompts.READING_USE)
    with as_the("editor"):
        offered = {use: [row["title"] for row in prompts.prompts_for(use)] for use in prompts.USES}
        told = refused(lambda: prompts.staff_part(prompts.WRITING_USE, prompt=prompt))
        part = prompts.staff_part(prompts.READING_USE, prompt=prompt, extra_instructions="Say that it costs GHS 45.00. Read the lid too.")
    seen = ([use for use, titles in offered.items() if title in titles], "is kept for" in told)
    check(seen == ([prompts.READING_USE], True), "a PIM Manager keeps a prompt for reading photos: an Editor is offered it for that work only, and it is refused for writing words", told[:110])
    seen = (part.amounts_removed, "45" in part.words(), part.words().index(prompts.STAFF_HEAD) < part.words().index("Read the lid"))
    check(seen == (1, False, True), "what the Editor adds for one run goes out as a wish under the fixed rules, with the amount of money taken out", part.extra)
    with as_the("manager"):
        frappe.db.set_value("PIM AI Prompt", prompt, "enabled", 0)
        keep()
    with as_the("editor"):
        still = title in [row["title"] for row in prompts.prompts_for(prompts.READING_USE)]
        told = refused(lambda: prompts.staff_part(prompts.READING_USE, prompt=prompt))
    with as_the("sales"):
        others = prompts.prompts_for(prompts.READING_USE)
    check((still, "switched off" in told, others) == (False, True, []), "switched off by the Manager, it is no longer offered or taken; somebody outside the PIM is offered none", told[:80])

    with as_the("editor"):
        page = source_text.view(product)
        told = refused(lambda: source_text.put_together(product))
    seen = (page["reads"], page["notes"], "Nothing has been read" in told)
    check(seen == (False, 0, True), "the AI is off, so nothing reads the pack: Put together what was read says there is nothing yet", told[:110])
    barcode = a_barcode()
    with a_pim_manager_sets(measure_at_check_in=1):
        with as_the("editor"):
            taken = check_in.start()["name"]
            check_in.add_photo(taken, "pack_front", a_photo(frappe.get_doc("PIM Check In", taken)))
            check_in_measures.save_barcode(taken, barcode)
            check_in.use_known_product(taken, product)
            keep()
    with as_the("editor"):
        page = source_text.put_together(product)
        other = simple.add_product("Journeys lamp for the table", "j_tool", barcode=barcode)
        keep()
    seen = (page["notes"], "<h3>Read from the check-in photos</h3>" in page["html"], barcode in page["html"], page["checked"])
    check(seen == (1, True, True, False), "the Editor photographs the pack and types its barcode, for a product we have: put together, the text holds the barcode under the name of its source", page["html"])
    seen = (other["name"], [(row["product"], row["why"]) for row in other["twins"]])
    check(seen == (None, [(product, "Same barcode")]), "the same goods started under another name, with that barcode: the lantern is shown and nothing is made", seen)

    words = page["html"] + "<h3>Front of the pack</h3><p>Solar lantern SL-20</p><ul><li>Light for six hours</li><li>Charges a phone by USB</li></ul>"
    with as_the("editor"):
        page = source_text.save(product, words, page["seen"])
        before = source_text.checked_source_text(product)
        opened = page["seen"]  # the page as a second person has it open from here on
        page = source_text.check(product, opened)
        keep()
        plain = source_text.checked_source_text(product)
    seen = (before, page["checked"], page["checked_by"], "- Light for six hours" in (plain or ""))
    check(seen == (None, True, "Editor", True), "the Editor types what the pack says and presses I have checked this text: only now is it the checked source text, in plain lines", (plain or "").replace("\n", " / "))
    with as_the("editor"):
        page = source_text.save(product, page["html"].replace("six hours", "eight hours"), page["seen"])
        keep()
    told = refused_to("manager", lambda: source_text.check(product, opened))
    seen = (page["checked"], source_text.checked_source_text(product), "while you had it open" in told)
    check(seen == (False, None, True), "a correction takes the check away, and a Manager who still has the old text open cannot check it unseen", told[:90])
    told = refused_to("reviewer", lambda: source_text.check(product, page["seen"]))
    with as_the("editor"):
        page = source_text.check(product, page["seen"])
        keep()
    seen = ("may not change" in told, page["checked"], "eight hours" in source_text.checked_source_text(product))
    check(seen == (True, True, True), "a Reviewer may not check it; the Editor reads it again and checks it: later work is given the corrected words", told[:80])


SEARCHED_FOR = (
    "solar lantern",
    "solar lamp with phone charger",
    "rechargeable lantern",
    "camping light",
    "lantern for lights out",
    "solar light for the house",
    "lamp with usb",
    "dumsor light",
    "emergency lantern",
    "small solar lamp",
)


@journey
@walk(a_customer_asks_for_a_product_new_to_us)
def words_for_one_shop_and_not_the_other():
    """Stage 3. An Editor writes words for one shop, with the phrases its customers search by, and copies them to a
    second shop as a draft. A Manager checks the first. The store app is given them for that shop alone."""
    from cetech_pim import api
    from cetech_pim.services import local_text

    product, english, matlao, cetech = WALK["product"], "en-GH", "medusa_cb", "medusa_cetech"
    words = {"title": "Solar lantern that charges your phone", "short_description": "Light when the power goes off, and a full phone in the morning."}
    with as_the("editor"):
        page = local_text.save(product, english, {**words, "search_words": "solar lantern, Accra"}, shop=matlao)
        few = page["phrases"]
        page = local_text.save(product, english, {"search_words": "\n".join(SEARCHED_FOR)}, shop=matlao)
        keep()
    seen = (few["count"], bool(few["advice"]), page["phrases"]["sent"] == list(SEARCHED_FOR), page["phrases"]["advice"], page["stage"]["key"])
    check(seen == (2, True, True, [], "draft"), "an Editor writes a title and a few words for the Matlao shop. Two search phrases bring advice and stop nothing; with ten there is none", few["advice"])
    with as_the("editor"):
        copy = local_text.copy(product, english, english, shop=matlao, to_shop=cetech)
        again = local_text.copy(product, english, english, shop=matlao, to_shop=cetech)
        keep()
    seen = (copy["copied"], copy["stage"]["key"], copy["phrases"]["sent"] == list(SEARCHED_FOR), again["copied"], again["name"] == copy["name"])
    check(seen == (True, "draft", True, False, True), "copied to the CETECH web shop: a draft of its own with the same boxes and phrases, and a second copy writes nothing", copy["phrases"]["advice"])
    with as_the("editor"):
        local_text.send(product, english, shop=matlao)
        keep()
    told = [refused_to(person, lambda: local_text.approve(product, english, shop=matlao)) for person in ("editor", "reviewer")]
    with as_the("manager"):
        stage = local_text.approve(product, english, shop=matlao)["stage"]["key"]
        keep()
    check((["approves texts" in why for why in told], stage) == ([True, True], "approved"), "sent for checking: neither the Editor nor a Reviewer may approve words for a shop, a PIM Manager does", told[1])
    given = api.approved_local_texts(product, sales_surface=matlao, country="GH")
    seen = [(row["only_here"], row["locale"], row["text"], row["search_words"]) for row in given]
    check(seen == [(True, english, words, list(SEARCHED_FOR))], "the store app is given the Matlao shop's own title, words and ten search phrases", len(given))
    others = [api.approved_local_texts(product, sales_surface=shop, country="GH") for shop in (cetech, "medusa_cg", None)]
    check(others == [[], [], []], "and nothing for the CETECH web shop, whose copy nobody has checked, nor for any other shop", others)
    with as_the("editor"):
        page = local_text.save(product, english, {"search_words": "\n".join(SEARCHED_FOR[:9])}, shop=matlao)
        keep()
    given = api.approved_local_texts(product, sales_surface=matlao, country="GH")
    seen = (page["stage"]["key"], len(page["phrases"]["sent"]), [len(row["search_words"]) for row in given])
    check(seen == ("draft", 9, [10]), "the Editor takes a phrase out afterwards: a new draft to be checked, and the shop keeps the ten that were approved", seen)


SETUP, WISH = "Bridge Delivery Set-up", "Bridge Product Delivery"


@contextmanager
def new_products_are_held():
    """Hold New Products Until Delivery Is Set Up, ticked on the shop's connection by a System Manager. Afterwards
    it is unticked again, as on every shop that has not asked for it."""
    with as_the("system"):
        connection_set(hold_until_delivery=1)
    try:
        yield
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        connection_set(hold_until_delivery=0)


def connection_set(store=STORE, **values):
    connection = frappe.get_doc("Bridge Store Connection", store)
    connection.update(values)
    connection.save()
    keep()


def on_the_send_list(product):
    """Where the newest change of a product itself stands on the shop's send list: its status and Held Because."""
    about = {"external_instance": STORE, "operation": "catalogue.product.save", "subject_name": product}
    rows = frappe.get_all("Bridge Outgoing Change", filters=about, fields=["status", "held_for"], order_by="creation desc", limit=1)
    return (rows[0].status, rows[0].held_for or "") if rows else None


def through_the_pim(product, code, shop):
    """The rest of a product's way through the PIM: a main picture, the shop it is offered in, the Editor who sends
    it, the Reviewer and the Manager who pass it, and the Manager who makes it ready. What stood in the way."""
    from cetech_pim.services import simple
    from cetech_pim.tests import factories as pim

    # The picture comes as prepare.py gives the other goods theirs: the practice system has no picture store.
    picture = pim.make_media_asset(code.lower().replace("-", "_"), code, source_type="External URL", external_url=f"https://example.com/{code}.jpg")
    pim.make_product_media(product, picture.name, "primary_image")
    keep()
    with as_the("editor"):
        simple.set_place(product, shop, 1)
        problems = [simple.product(product)["left"], simple.send_for_check(product)["problems"]]
        keep()
    with as_the("reviewer"):
        problems.append(simple.pass_product(product)["problems"])
        keep()
    with as_the("manager"):
        problems.append(simple.pass_product(product)["problems"])
        problems.append(simple.make_ready_for_shops(product)["problems"])
        keep()
    return [problem for problem in problems if problem]


@journey
@walk(the_till_sells_it_before_the_web, words_for_one_shop_and_not_the_other)
def a_new_product_waits_for_the_delivery_set_up():
    """The product is approved for the Matlao shop. The shop holds new products until a person has checked what it
    offers for delivery, and this one is to be collected. Then it goes by itself, is ordered, paid and handed over."""
    from cetech_commerce_bridge import delivery_setup, simple
    from cetech_commerce_bridge.medusa import delivery_choices, products
    from cetech_commerce_bridge.sending import HELD_NO_DELIVERY_SETUP, HELD_NO_PICK_UP
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    product, code = WALK["product"], WALK["code"]
    on_sale = sku(code)
    for doctype in (SETUP, WISH):  # of an earlier run: the shop starts without a set-up
        for name in frappe.get_all(doctype, filters={"external_instance": STORE}, pluck="name"):
            frappe.delete_doc(doctype, name)
    problems = through_the_pim(product, code, "medusa_cb")
    state = frappe.db.get_value("PIM Product Model", product, "editorial_state")
    check((problems, state) == ([], "Approved"), "the Editor sends the product for checking, a Reviewer and a Manager pass it, and it is made ready for the Matlao shop", problems or state)

    with new_products_are_held():
        send_products()
        seen = (on_the_send_list(product), medusa.variant(on_sale))
        check(seen == (("Waiting", HELD_NO_DELIVERY_SETUP), None), "the shop holds new products until its delivery is set up: the lantern waits on the send list, No Delivery Set-up for This Shop Yet", seen)
        with as_the("manager"):
            page = delivery_setup.shop_words(STORE)
            lines = [group["count"] for group in simple.home()["groups"] if group["key"] == f"delivery-{STORE}"]
        seen = (page["hold"], page["set_up"], page["waiting"], lines)
        check(seen == (True, False, 1, [1]), "Orders and Shops shows a PIM Manager one product waiting for a delivery set-up at this shop", seen)
        drill = frappe.db.get_value("PIM SKU", {"erp_item": "J-DRILL"}, "product_model")
        with as_the("manager"):
            products.send_products_now(STORE, product=drill, again=1)
            keep()
        send()
        check(on_the_send_list(drill) == ("Sent", ""), "the drill, which the shop has, is sent again meanwhile: a product at the shop is never held", on_the_send_list(drill))

        offer = {"doctype": SETUP, "external_instance": STORE, "country": "Ghana"}
        offer["choices"] = [{"title": "Brought to your door in Accra", "kind": "Delivery", "promise": "Next working day"}]
        told = [refused_to("editor", lambda: frappe.get_doc(offer).insert())]
        with as_the("manager"):
            frappe.get_doc({"doctype": WISH, "product": product, "external_instance": STORE, "wish": "Pick-up only"}).insert()
            setup = frappe.get_doc(offer).insert()
            keep()
        told.append(refused_to("editor", lambda: delivery_setup.confirm(setup.name)))
        send()
        waits = on_the_send_list(product)
        with as_the("manager"):
            counts = delivery_setup.confirm(setup.name)["counts"]
            keep()
        send()
        seen = ([bool(why) for why in told], waits, counts, on_the_send_list(product))
        right = ([True, True], ("Waiting", HELD_NO_DELIVERY_SETUP), True, ("Waiting", HELD_NO_PICK_UP))
        check(seen == right, "a PIM Manager writes a set-up for Ghana with one delivery choice, and that the lantern is Pick-up only. Checked, the set-up counts, and the lantern still waits: No Pick-up Choice at This Shop Yet", seen)

        with as_the("manager"):
            read = delivery_choices.read_choices(setup.name)
            keep()
        setup.reload()
        kinds = {row.kind for row in setup.choices if row.shop_reference}
        send()
        seen = (read["changed"], kinds, delivery_setup.counts(setup.name), on_the_send_list(product))
        right = (True, {"Delivery", "Pick-up"}, False, ("Waiting", HELD_NO_DELIVERY_SETUP))
        check(seen == right, "Read the delivery choices from the shop: Medusa's own choices for Ghana come in, for delivery and for pick-up. What is offered has changed, so the check is taken back", read["message"])
        with as_the("manager"):
            for row in setup.choices:
                row.promise = row.promise or "As the shop says at the checkout"
            setup.save()
            counts = delivery_setup.confirm(setup.name)["counts"]
            keep()
        send()
        found = medusa.product(on_sale) or {}
        seen = (counts, on_the_send_list(product), found.get("shops"))
        check(seen == (True, ("Sent", ""), {"Matlao shop", "CETECH Next.js shop"}), "the Manager types the promises and presses I have checked this set-up: at the next round the lantern goes to Medusa by itself", seen)
        words = [row["text"].get("title") for row in found.get("beside", {}).get("cetech_local_texts") or [] if row.get("only_here")]
        check(words == ["Solar lantern that charges your phone"], "the Matlao shop's own words go with it", words)
        # The change that waited was worked out before the wish was written, and went as it was.
        send_products()
        wish = (medusa.product(on_sale) or {}).get("beside", {}).get("cetech_delivery_wish")
        check(wish == "pick_up_only", "the next hourly round tells Medusa that the lantern is to be collected", wish)

    check(not frappe.db.get_value("Bridge Store Connection", STORE, "hold_until_delivery"), "the box on the connection is unticked again")
    send_stock()
    on_offer = medusa.on_offer(on_sale)
    order = medusa.order([(on_sale, 1)], delivery="Pick up")
    read_orders()
    sale = draft(order["id"])
    seen = (on_offer, sale.docstatus, flt(sale.grand_total, 2), flt(order["total"], 2))
    check(seen == (2, 0, 60, 60), "four on the shelf are two on offer; a shopper orders one to collect and pays: a draft Sales Order for 60.00", seen)
    with as_the("sales"):
        sale.submit()
        note = submitted(make_delivery_note(sale.name))
    send()
    told = medusa.staff(f"orders/{order['id']}", fields="id,fulfillment_status")["order"]["fulfillment_status"]
    seen = (note.docstatus, shelf(code), told in ("fulfilled", "shipped", "delivered"))
    check(seen == (1, 3, True), "the sales person submits the order and hands the lantern over with a Delivery Note: three are left, and Medusa knows", (seen, told))


# Each shop's own words, and where wholesale begins
# -------------------------------------------------


@contextmanager
def quantity_prices_in_every_shop():
    """Quantity Prices ticked by a System Manager on the line of each Medusa sales channel that is a shop. Medusa
    keeps the steps on the variant for every channel, so a product gets them only when every shop it stands in is
    ticked. Afterwards the lines are as they were."""

    def lines(ticks):
        connection = frappe.get_doc("Bridge Store Connection", STORE)
        was = {line.name: line.quantity_prices for line in connection.medusa_channels}
        for line in connection.medusa_channels:
            line.quantity_prices = ticks.get(line.name, 1 if line.sales_surface else 0)
        connection.save()
        keep()
        return was

    with as_the("system"):
        was = lines({})
    try:
        yield
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        lines(was)


def quantity_price(code, start, end, off):
    """A selling Pricing Rule on one Item, for everyone: so many percent off from `start` pieces up to `end`."""
    rule = {"apply_on": "Item Code", "items": [{"item_code": code}], "selling": 1, "company": SHOP, "currency": "GHS", "min_qty": start, "max_qty": end}
    price = {"price_or_product_discount": "Price", "rate_or_discount": "Discount Percentage", "discount_percentage": off}
    return frappe.get_doc({"doctype": "Pricing Rule", "title": f"Journeys, {code} from {start} to {end}", **rule, **price}).insert()


def words_at_medusa(on_sale):
    """What Medusa holds of a product's words for places and shops: each shop's own by sales channel, and of each
    row whether it is for one shop alone, which channels may show it, and its search phrases."""
    beside = medusa.product(on_sale)["beside"]
    rows = [(row.get("only_here"), row.get("channels"), row.get("search_words")) for row in beside.get("cetech_local_texts") or []]
    return beside.get("cetech_words_by_channel"), rows


@journey
@walk(a_new_product_waits_for_the_delivery_set_up)
def each_shop_its_own_words_and_where_wholesale_begins():
    """The lantern stands in two shops at Medusa, and only the Matlao shop has words of its own. With the boxes on
    the connection ticked, Medusa is told whose words they are, with the phrases its customers search by, and where
    wholesale begins: above the last quantity price a customer may still buy. Unticked, the shop is sent what it
    was sent before. Read back from the real Medusa each time."""
    from cetech_pim import api

    code = WALK["code"]
    on_sale, phrases = sku(code), list(SEARCHED_FOR)
    shops = {line.sales_surface: line.medusa_sales_channel for line in frappe.get_doc("Bridge Store Connection", STORE).medusa_channels}
    matlao = shops["medusa_cb"]
    seen = words_at_medusa(on_sale)
    check(seen == (None, [(True, None, None)]), "the lantern stands in both shops at Medusa with one row of words for one shop alone, and nothing says which shop, nor which phrases its customers search by", seen)

    with a_system_manager_sets(send_shop_words=1):
        send_products()
        own, rows = words_at_medusa(on_sale)
        hers = ((own or {}).get(matlao) or {}).get("en-GH") or {}
        seen = (sorted(own or {}) == [matlao], hers.get("title"), hers.get("search_words") == phrases, rows == [(True, [matlao], phrases)])
        right = (True, "Solar lantern that charges your phone", True, True)
        check(seen == right, "a System Manager ticks Send Each Shop's Own Words: at the next round Medusa holds the Matlao shop's title, words and ten search phrases under that shop's sales channel, and the row names the channel that may show it", hers)
        check(shops["medusa_cetech"] not in (own or {}), "the CETECH web shop, whose copy of the words nobody has checked, has none there", sorted(own or {}))

        with as_the("sales"):
            rules = [quantity_price(code, *step).name for step in ((5, 9, 5), (10, 30, 10))]
            keep()
        with quantity_prices_in_every_shop():
            send_products()
            facts, steps = medusa.prices(on_sale)
            seen = (steps, facts.get("cetech_wholesale_from"))
            check(seen == ([(60, None, None), (57, 5, 9), (54, 10, 30)], None), "a sales manager takes 5% off from five lanterns and 10% off from ten to thirty, and Quantity Prices is ticked on both shops' lines: Medusa has the steps, the last one ending at thirty, so 31 would cost the price of one again", seen)
            with a_system_manager_sets(say_wholesale_from=1, send_company_skus=1):
                send_products()
                facts, steps = medusa.prices(on_sale)
                seen = (steps, facts.get("cetech_wholesale_from"))
                check(seen == ([(60, None, None), (57, 5, 9), (54, 10, None)], 31), "Say Where Wholesale Begins is ticked: the last step is sent without its end, so 31 and more keep its price, and the variant says that wholesale begins at 31", seen)
                codes = api.company_skus(item_code=code)
                # An empty list is one that was taken back: the journey of two companies leaves it so on every product.
                seen = (frappe.db.get_value("Bridge Store Connection", STORE, "several_sellers"), bool(facts.get("cetech_sellers")), list(codes), medusa.variant(codes.get(SHOP) or "none"))
                check(seen == (0, False, [SHOP], None), "Send Each Company's SKU is ticked too. Several Companies May Sell the Same Product is not, so Medusa is given no list of sellers, and the company's own SKU for the lantern goes nowhere", codes)
        with as_the("sales"):
            for rule in rules:
                frappe.get_doc("Pricing Rule", rule).update({"disable": 1}).save()
            keep()
    send_products()
    seen = (*words_at_medusa(on_sale), *reversed(medusa.prices(on_sale)))
    seen = (*seen[:3], seen[3].get("cetech_wholesale_from"))
    check(seen == ({}, [(True, None, None)], [(60, None, None)], None), "every box is unticked again: at the next round the row is as it was, the list of each shop's own words goes once more, empty, and the lantern has its one price", seen)


TRADE = "Journeys trade"
TRADE_PRICES = f"{TRADE} (before VAT)"


def a_trade_group():
    """Business customers with a price list of their own, written before VAT, as erpnext/bridge/ghana_setup.py makes
    such groups: gloves at 9.00, and at 8.00 from 31 pairs. With the VAT that is 10.80 and 9.60."""

    def there(doctype, name, **values):
        if not frappe.db.exists(doctype, name):
            frappe.get_doc({"doctype": doctype, **values}).insert()

    there("Customer Group", "Wholesale", customer_group_name="Wholesale", parent_customer_group="All Customer Groups", is_group=1)
    there("Price List", TRADE_PRICES, price_list_name=TRADE_PRICES, currency="GHS", selling=1, enabled=1)
    there("Customer Group", TRADE, customer_group_name=TRADE, parent_customer_group="Wholesale", default_price_list=TRADE_PRICES)
    there("Item Price", {"item_code": "J-GLOVE", "price_list": TRADE_PRICES}, item_code="J-GLOVE", price_list=TRADE_PRICES, price_list_rate=9)
    keep()


def bulk_price(code, start, end, **price):
    """A price for more pieces, for everyone or for one Customer Group, on one price list."""
    rule = {"apply_on": "Item Code", "items": [{"item_code": code}], "selling": 1, "company": SHOP, "currency": "GHS", "min_qty": start, "max_qty": end}
    return frappe.get_doc({"doctype": "Pricing Rule", "title": f"Journeys, {code} from {start}", "price_or_product_discount": "Price", **rule, **price}).insert()


@journey
def thirty_and_thirty_one_pieces():
    """The owner's test F: "With a test final bulk band of 21-30, compare 30 and 31 as guest and eligible trade
    buyer." A guest's 31 cost what one of 30 does, and wholesale begins there; the trade buyer, signed in, pays the
    trade price. Medusa does not let the store app's key write trade prices yet (CETECH_Medusa issue 64), so a
    person puts the prices that the store app worked out into Medusa by hand; that step is not proven here."""
    from cetech_commerce_bridge import bulk_prices
    from cetech_commerce_bridge.medusa import trade_prices

    a_trade_group()
    shelves_are_filled()
    code = "J-GLOVE"
    on_sale = sku(code)
    for old in frappe.get_all("Pricing Rule", {"disable": 0, "for_price_list": ("in", (PRICES, TRADE_PRICES))}, pluck="name"):
        if code in frappe.get_all("Pricing Rule Item Code", {"parent": old}, pluck="item_code"):
            frappe.db.set_value("Pricing Rule", old, "disable", 1)  # left by an earlier run that broke off
    rules = []
    try:
        with as_the("sales"):
            for start, end, off in ((11, 20, 5), (21, 30, 10)):
                rules.append(bulk_price(code, start, end, rate_or_discount="Discount Percentage", discount_percentage=off, for_price_list=PRICES).name)
            said = bulk_prices.above(rules[-1])
            keep()
        dearer = till_price("Walk in", code, 31)
        check((till_price("Walk in", code, 30), dearer, said) == (324, 372, {"ends": 30, "start": 31, "may": True}), "10% off ends at 30 pairs: 30 cost 324 and 31 cost 372, and the price rule's page says so", (dearer, said))
        with as_the("sales"):
            rules.append(bulk_prices.go_on(rules[-1]))
            rules.append(bulk_price(code, 31, 0, rate_or_discount="Rate", rate=8, for_price_list=TRADE_PRICES, applicable_for="Customer Group", customer_group=TRADE).name)
            keep()
        check(till_price("Walk in", code, 31) == 334.8, "a sales manager presses Let this price go on above 30: 31 pairs cost 334.80, 10.80 each like 30", till_price("Walk in", code, 31))

        with quantity_prices_in_every_shop(), a_system_manager_sets(say_wholesale_from=1):
            send_products()
            facts, steps = medusa.prices(on_sale)
            seen = (steps, facts.get("cetech_wholesale_from"))
            check(seen == ([(12, None, None), (11.4, 11, 20), (10.8, 21, None)], 31), "Medusa has the last bulk price without an end, and says that wholesale begins at 31", seen)
            guest = [medusa.basket([(on_sale, pairs)])["item_total"] for pairs in (30, 31)]
            check(guest == [324, 334.8], "a guest's basket: 30 pairs 324.00, 31 pairs 334.80", guest)

            row = {"customer_group": TRADE, "price_list": TRADE_PRICES, "prices_include_vat": 0}
            with as_the("system"):
                connection_set(trade_groups=[row], send_trade_prices=1)
            trade_prices.queue_trade_prices(STORE)
            keep()
            note = frappe.get_doc("Bridge Store Connection", STORE).trade_groups[0].last_note or ""
            check("no Company for Orders" in note, "prices before VAT, and nobody said for which company the shop sells: nothing is sent, because the VAT to add is not known", note[:120])
            with a_system_manager_sets(order_company=SHOP, order_warehouse="Stores - CB"):
                counts = trade_prices.queue_trade_prices(STORE)
                keep()
                send()
                change = frappe.get_last_doc("Bridge Outgoing Change", {"operation": trade_prices.TRADE_PRICES})
                prices = json.loads(change.payload)["prices"]
                seen = (counts.prices, sorted((line["min_quantity"] or 1, line["amount"]) for line in prices))
                check(seen == (2, [(1, 10.8), (31, 9.6)]), "with the company known the trade prices are worked out with their VAT: 10.80, and 9.60 from 31 pairs", seen)
                check((change.status, "403" in (change.last_error or "")) == ("Needs Attention", True), "this Medusa does not let the store app write them yet: the change waits for a person", change.last_error)
                buyer, number = medusa.sign_in(str(uuid.uuid4()), f"kiosk-{frappe.generate_hash(length=8)}@example.test")
                with medusa.prices_put_in_by_hand(f"{TRADE} {frappe.generate_hash(length=5)}", prices, [number]):
                    theirs = [medusa.basket([(on_sale, pairs)], who=buyer)["item_total"] for pairs in (30, 31)]
                    check(theirs == [324, 297.6], "a person puts them into Medusa's own admin: the trade buyer, signed in, pays 324.00 for 30 pairs and 297.60 for 31", theirs)
                    guest = medusa.basket([(on_sale, 31)])["item_total"]
                    check(guest == 334.8, "a guest still pays 334.80 for 31, and sees no trade price", guest)
                    order = medusa.order([(on_sale, 31)], who=buyer)
                    read_orders()
                    sale = draft(order["id"])
                    seen = (sale.docstatus, flt(sale.items[0].qty), flt(sale.grand_total))
                    check(seen == (0, 31, 297.6), "the trade buyer orders 31 pairs: the draft Sales Order says 297.60 too, tax included", seen)
                    medusa.staff(f"orders/{order['id']}/cancel", "POST")
                    read_orders()  # its draft lets go of the 31 pairs, or the next journey counts them wrong
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        connection_set(trade_groups=[], send_trade_prices=0)
        for rule in rules:
            frappe.db.set_value("Pricing Rule", rule, "disable", 1)
        frappe.clear_cache(doctype="Pricing Rule")
        keep()
        send_products()
        send_stock()


def till_price(customer, code, pieces):
    """What the till would ask for so many pieces. Nothing is saved."""
    profile = frappe.get_cached_doc("POS Profile", till())
    sale = frappe.new_doc("Sales Invoice")
    sale.update({"is_pos": 1, "is_created_using_pos": 1, "pos_profile": profile.name, "company": SHOP, "customer": customer})
    sale.append("items", {"item_code": code, "qty": pieces, "warehouse": profile.warehouse})
    sale.set_missing_values()
    sale.calculate_taxes_and_totals()
    return flt(sale.grand_total, 2)


DOOR_KEYS = {}


def door_key(name):
    """The API key of a shop's login, made by a System Manager, who gives it to the shop's team."""
    from frappe.core.doctype.user.user import generate_keys

    if name not in DOOR_KEYS:
        with as_the("system"):
            secret = generate_keys(login(name))["api_secret"]
            keep()
        DOOR_KEYS[name] = f"token {frappe.db.get_value('User', login(name), 'api_key')}:{secret}"
    return DOOR_KEYS[name]


def at_the_door(name, method="receive", **sent):
    """A shop's login sends what a customer asked for, asks where a request stands, or says that its customers are
    told. Over HTTP, as a shop does: the status of the answer, and what it said."""
    address = f"http://127.0.0.1:8000/api/method/cetech_commerce_bridge.customer_requests.{method}"
    headers = {"Authorization": door_key(name), "Host": SITE[0]}
    how = ("POST", {"json": sent}) if method in ("receive", "told") else ("GET", {"params": sent})
    answer = requests.request(how[0], address, headers=headers, timeout=60, **how[1])
    said = answer.json()
    words = " ".join(json.loads(message)["message"] for message in json.loads(said.get("_server_messages") or "[]"))
    return answer.status_code, said.get("message") or frappe.utils.strip_html(words)


@journey
def the_shops_door_for_what_customers_ask():
    """An online shop sends what its customers asked for and could not get, with a login of its own that may do
    nothing else. Who is let in, what is refused, and what the shop is told when it asks where a request stands."""
    from cetech_commerce_bridge import customer_requests

    for name in frappe.get_all(ASK, filters={"external_instance": ("is", "set"), "status": ("not in", (TOLD, CLOSED))}, pluck="name"):
        customer_requests.close_without_goods(name, "Left by an earlier run of the journeys")
    keep()
    number = f"ask_{frappe.generate_hash(length=8)}"
    asked = {"request_id": number, "customer_name": "Efua Test", "phone": "0200000002", "sku": sku("J-GLOVE"), "quantity": 2, "town": "Kumasi"}
    was = frappe.db.count(ASK)
    off = at_the_door("shop_matlao", **asked)
    check((off[0], was) == (403, frappe.db.count(ASK)), "the shop's door is shut until a System Manager opens it: 403, and nothing is written down", off)
    door = {"receive_customer_requests": 1, "customer_requests_from": login("shop_matlao")}
    told = [refused_to("manager", lambda: connection_set(**door))]
    told.append(refused_to("system", lambda: connection_set(receive_customer_requests=1)))
    told.append(refused_to("system", lambda: connection_set(**{**door, "customer_requests_from": login("shop_second")})))
    seen = [bool(told[0]), "Choose The Shop" in told[1], "its own login" in told[2]]
    check(seen == [True, True, True], "a PIM Manager may not open it; a System Manager must name the shop's login, and not one that sends another shop's requests", told[2][:110])
    try:
        with as_the("system"):
            connection_set(**door)
        nowhere = at_the_door("shop_matlao", **asked)
        check(nowhere[0] == 417 and "nowhere to go" in nowhere[1], "opened without a company and a shop or store for the requests, the door says that they have nowhere to go", nowhere)
        told = refused_to("system", lambda: connection_set(order_company=SHOP, order_warehouse="Stores - CB"))
        check(not told, "the System Manager fills in Company for Orders and Warehouse for Order Lines on the Medusa shop's connection, as the page says", told[:140])
        # Where that is refused, the second shop, whose connection has the two, sends instead. It is no Medusa
        # shop, and such a shop's code is matched by the Item's own code.
        shop, second = ("shop_second", "shop_matlao") if told else ("shop_matlao", "shop_second")
        asked["sku"] = "J-GLOVE" if told else asked["sku"]
        stranger = at_the_door("shop_without_role", **asked)
        check((stranger[0], was) == (403, frappe.db.count(ASK)), "a login without the role Customer Request Sender is turned away", stranger)

        first = at_the_door(shop, **{**asked, "company": OWNER, "warehouse": "Stores - CETECH", "status": TOLD})
        again = at_the_door(shop, **{**asked, "quantity": 50})
        frappe.db.rollback()  # to see what the web server wrote
        request = frappe.get_doc(ASK, first[1]["reference"]) if first[0] == 200 else frappe._dict()
        seen = (first[0], again == first, frappe.db.count(ASK) - was, request.company, request.warehouse, request.item, request.quantity, request.asked_through)
        right = (200, True, 1, SHOP, "Stores - CB", "J-GLOVE", 2, "At the online shop")
        check(seen == right, "the shop's own login sends a request for two pairs of gloves: written down once, for the company and shop of its connection whatever the message says", seen)
        stands_ = at_the_door(shop, "status", request_id=number)
        check((request.status, stands_) == ("In stock, tell the customer", (200, {"status": "in_stock"})), "we have them, so it stands as In stock, tell the customer; the shop asks and is told in_stock, in one word", stands_)
        other = at_the_door(second, **asked)
        theirs = at_the_door(second, "status", request_id=number)
        seen = (other[0], "another shop" in str(other[1]), theirs[0])
        check(seen == (417, True, 404), "a second shop that sends the same number is refused, and is not told where the first shop's request stands", (other, theirs))
        nobody = at_the_door(shop, **{**asked, "request_id": number + "_2", "phone": ""})
        check(nobody[0] == 417 and "phone or email" in str(nobody[1]), "a request without a phone number or an email is refused, and the answer names what is missing", nobody)
        unknown = at_the_door(shop, **{**asked, "request_id": number + "_3", "sku": "NOT-OURS-1", "asked_for": "A kettle with a whistle"})
        waits = at_the_door(shop, "status", request_id=number + "_3")
        frappe.db.rollback()
        new = frappe.get_doc(ASK, unknown[1]["reference"]) if unknown[0] == 200 else frappe._dict()
        seen = (new.status, new.item, "NOT-OURS-1" in (new.note or ""), waits)
        check(seen == (WAITS_FOR_PRODUCT, None, True, (200, {"status": "waiting"})), "a code ERPNext does not know is kept in the note: the request waits for its product, and the shop is told waiting", seen)

        before = to_tell()
        with as_the("sales"):
            customer_requests.customer_told(request.name)
            customer_requests.close_without_goods(new.name, "We do not sell kettles with a whistle")
            keep()
        ends = [at_the_door(shop, "status", request_id=number + part)[1] for part in ("", "_3")]
        seen = (before - to_tell(), ends)
        check(seen == (1, [{"status": "told"}, {"status": "closed"}]), "shop staff tell the one customer and close the other request: the shop is told told and closed", seen)
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        connection_set(receive_customer_requests=0, customer_requests_from=None, order_company=None, order_warehouse=None)
    shut = at_the_door("shop_matlao", "status", request_id=number)
    check(shut[0] == 403, "the door is shut again, as on every shop that has not asked for it", shut)


def shops_doors(ticked=1, **shops):
    """A System Manager's save of the Medusa store's connection: on the line of each shop named (by the Sales
    Channel its orders get), that shop's own login for customers' requests and the shop or store they are for;
    on every other line neither. `ticked`: Receive Customer Requests from This Store."""
    connection = frappe.get_doc("Bridge Store Connection", STORE)
    for row in connection.medusa_channels:
        row.requests_login, row.requests_warehouse = shops.get(row.sales_channel.replace(" ", "_"), (None, None))
    connection.receive_customer_requests = ticked
    connection.save()
    keep()


@journey
def two_shops_of_one_store_each_have_their_own_door():
    """One Medusa store holds two shops, built by two teams and selling for two companies, and is paid for three.
    That is the staging store of 26 December 2026, where the door for customers' requests could not be opened:
    it knew one login and one company for a whole store, and the store could not even be given that company.
    Each shop's line now names its own login and the shop or store its requests are for."""
    from cetech_commerce_bridge import customer_requests

    for name in frappe.get_all(ASK, filters={"external_instance": ("is", "set"), "status": ("not in", (TOLD, CLOSED))}, pluck="name"):
        customer_requests.close_without_goods(name, "Left by an earlier run of the journeys")
    keep()
    connection = frappe.get_doc("Bridge Store Connection", STORE)
    channel = {row.sales_channel: row.medusa_sales_channel for row in connection.medusa_channels}
    surfaces = [{"sales_surface": row.sales_surface, "company": row.company} for row in connection.medusa_surfaces]
    paid = sorted({frappe.db.get_value("Account", row.account, "company") for row in connection.payment_accounts})
    one = [row for row in surfaces if row["company"] == SHOP]
    part = frappe.generate_hash(length=8)
    mine, theirs = f"matlao_{part}", f"web_{part}"
    gloves = {"request_id": mine, "customers": 3, "sku": sku("J-GLOVE"), "quantity": 4}
    fans = {"request_id": theirs, "customers": 2, "sku": sku("J-FAN"), "quantity": 5}
    matlao, web = (login("shop_matlao"), "Stores - CB"), (login("shop_web"), "Stores - CETECH")
    try:
        # The store as staging has it: every sales surface sells for the one company, and three are paid there.
        with as_the("system"):
            connection_set(medusa_surfaces=one)
        told = refused_to("system", lambda: connection_set(order_company=SHOP, order_warehouse="Stores - CB"))
        check((len(paid), told) == (3, ""), "a store whose sales surfaces all sell for one company, and that is paid for three, can be given its Company for Orders (staging refused it on 26 December)", (paid, told[:160]))
        with as_the("system"):
            connection_set(order_company=None, order_warehouse=None, medusa_surfaces=surfaces)

        shut = at_the_door("shop_web", **fans)
        check(shut[0] == 403, "the web shop's own login is turned away while no line names it: 403", shut)
        told = [
            refused_to("manager", lambda: shops_doors(Matlao_app=matlao, CETECH_web_store=web)),
            refused_to("system", lambda: shops_doors(Matlao_app=matlao, CETECH_web_store=(web[0], None))),
            refused_to("system", lambda: shops_doors(Matlao_app=matlao, CETECH_web_store=(matlao[0], web[1]))),
            refused_to("system", lambda: shops_doors(Matlao_app=matlao, CETECH_web_store=(web[0], RECEIVING))),
            refused_to("system", lambda: shops_doors(Matlao_app=matlao, CETECH_web_store=(login("shop_second"), web[1]))),
        ]
        seen = [bool(told[0]), "needs both" in told[1], "named twice" in told[2], "still wait to be counted and checked" in told[3], "already sends the customer requests" in told[4]]
        check(seen == [True] * 5, "a PIM Manager may not set it up; the save refuses a login without its shop or store, one login for two shops, a warehouse for goods still to be checked, and a login another store's shop uses", [words[:90] for words in told])
        told = refused_to("system", lambda: shops_doors(Matlao_app=matlao, CETECH_web_store=web))
        has = frappe.db.get_value("Bridge Store Connection", STORE, ["order_company", "order_warehouse", "customer_requests_from"])
        check((told, has) == ("", (None, None, None)), "a System Manager names each shop's login and shop or store on its line and ticks the box; the store itself has no login, no Company for Orders and no warehouse", (told[:140], has))

        first, second = at_the_door("shop_matlao", **gloves), at_the_door("shop_web", **fans)
        frappe.db.rollback()  # to see what the web server wrote
        asked = [frappe.get_doc(ASK, answer[1]["reference"]) if answer[0] == 200 else frappe._dict() for answer in (first, second)]
        seen = [(request.company, request.warehouse, request.shop_channel, request.item, request.quantity) for request in asked]
        right = [(SHOP, "Stores - CB", channel["Matlao app"], "J-GLOVE", 4), (OWNER, "Stores - CETECH", channel["CETECH web store"], "J-FAN", 5)]
        check(seen == right, "each shop sends a line of its own: Matlao's stands in Consolidated Businesses' books at its shop, the web shop's in CETECH Ghana's at its store, each with its sales channel", seen)
        seen = (asked[1].status, frappe.db.get_value("Material Request", asked[1].material_request, ["company", "docstatus"]) if asked[1].material_request else None)
        check(seen == (ON_A_REQUEST, (OWNER, 0)), "the web shop's five fans are not in its store, so they go on CETECH Ghana's own draft Material Request", seen)

        other = at_the_door("shop_web", **gloves)
        more = at_the_door("shop_web", **{**gloves, "customers": 9, "quantity": 12})
        back = at_the_door("shop_web", request_id=mine, quantity=0)
        stands_ = at_the_door("shop_web", "status", request_id=mine)
        finished = at_the_door("shop_web", "told", request_id=mine)
        both = at_the_door("shop_web", "statuses", request_ids=json.dumps([mine, theirs]))
        frappe.db.rollback()
        still = frappe.db.get_value(ASK, asked[0].name, ["quantity", "customers", "status"])
        seen = ([answer[0] for answer in (other, more, back)], all("another shop" in str(answer[1]) for answer in (other, more, back)), stands_[0], finished[0], sorted(both[1]) if both[0] == 200 else both, still == (4, 3, asked[0].status))
        check(seen == ([417, 417, 417], True, 404, 404, [theirs], True), "the web shop cannot send, change or take back Matlao's line, is not told where it stands and cannot finish it; asked about both numbers, it is told of its own only", seen)
        own = at_the_door("shop_matlao", "status", request_id=mine)
        reverse = at_the_door("shop_matlao", "status", request_id=theirs)
        check((own[0], reverse[0]) == (200, 404), "Matlao is told where its own line stands, and nothing of the web shop's", (own, reverse))

        joined = at_the_door("shop_web", **{**fans, "customers": 4, "quantity": 9})
        gone = at_the_door("shop_web", request_id=theirs, quantity=0)
        frappe.db.rollback()
        seen = (joined[1].get("changed") if joined[0] == 200 else joined, gone[1].get("changed") if gone[0] == 200 else gone, frappe.db.get_value(ASK, asked[1].name, "status"))
        check(seen == (True, True, CLOSED), "the web shop itself adds two customers to its own line, then takes the line back: closed, and its pieces come off the draft", seen)
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        connection_set(order_company=None, order_warehouse=None, medusa_surfaces=surfaces)
        shops_doors(ticked=0)
        for name in frappe.get_all(ASK, filters={"request_id": ("in", (mine, theirs)), "status": ("not in", (TOLD, CLOSED))}, pluck="name"):
            customer_requests.close_without_goods(name, "The journey of two shops of one store is over")
        keep()
    shut = [at_the_door(name, "status", request_id=number)[0] for name, number in (("shop_matlao", mine), ("shop_web", theirs))]
    check(shut == [403, 403], "the box unticked and the lines emptied again: both shops' logins are turned away", shut)


@contextmanager
def a_shops_door():
    """The door a shop's line comes in by: the Medusa shop's own, opened by a System Manager for what follows,
    where its connection can be given the company and the shop its customers' requests are for. Whether it can
    is a line of the_shops_door_for_what_customers_ask. Where it cannot, the second shop's door, which stands
    open. The shop's login, and the code that shop knows an Item by."""
    door = {"receive_customer_requests": 1, "customer_requests_from": login("shop_matlao"), "order_company": SHOP, "order_warehouse": "Stores - CB"}
    was = frappe.db.get_value("Bridge Store Connection", STORE, list(door), as_dict=True)
    told = refused_to("system", lambda: connection_set(**door))
    try:
        yield ("shop_second", str) if told else ("shop_matlao", sku)
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        connection_set(**was)


@journey
@orders_and_receipts_first()
def a_shop_adds_up_what_its_customers_asked_for():
    """An online shop adds up what three of its customers asked for and sends one line, without a name, a phone or
    an email. A fourth customer joins, and the line and its row on the draft Material Request follow. Once the buyer
    has submitted the Material Request the numbers stay. The goods come, nobody at CETECH has anyone to ring, and
    the shop says that it has told its customers. Then a customer who did give her name asks to be erased."""
    from cetech_commerce_bridge import customer_requests, erasing

    code = "J-KETTLE"
    nothing_is_coming(code)
    number, day = f"line_{frappe.generate_hash(length=8)}", str(add_days(today(), 10))
    with a_shops_door() as (shop, code_of):
        line = {"request_id": number, "sku": code_of(code), "missing": "sold_out", "quantity": 3, "customers": 3}
        line.update(needed_by=day, town="Kumasi", buying_as=["retail", "wholesale"])
        first = at_the_door(shop, **line)
        frappe.db.rollback()  # to see what the web server wrote
        request = frappe.get_doc(ASK, first[1]["reference"]) if first[0] == 200 else frappe._dict()
        seen = (first[0], (request.customer_name, request.phone, request.email), request.customers, request.status, asked_on(request.material_request))
        right = (200, (None, None, None), 3, ON_A_REQUEST, (True, [(code, 3)]))
        check(seen == right, "an online shop sends one line for three of its customers who found the kettle sold out: no name, phone or email is kept, and three kettles join the draft Material Request", (shop, request.missing, request.buying_as, seen))
        to_ring = to_tell()

        more = at_the_door(shop, **{**line, "quantity": 5, "customers": 4})
        same = at_the_door(shop, **{**line, "quantity": 5, "customers": 4})
        frappe.db.rollback()
        request.reload()
        seen = (more[1], same[1], request.quantity, request.customers, asked_on(request.material_request))
        took = {"received": True, "reference": request.name}
        check(seen == ({**took, "changed": True}, took, 5, 4, (True, [(code, 5)])), "a fourth customer joins, and the shop sends the line again with five kettles for four: the line has the new numbers and its row on the draft follows. Sent once more, nothing changes", seen)

        where = {"status": "on_order", "material_request": request.material_request, "expected_by": day}
        alone = at_the_door(shop, "status", request_id=number)
        among = at_the_door(shop, "statuses", request_ids=json.dumps([number, "not_this_shops"]))
        early = at_the_door(shop, "told", request_id=number)
        seen = (alone, among, early[0], "not here" in str(early[1]))
        check(seen == ((200, where), (200, {number: where}), 417, True), "the shop asks where the line stands, alone and among many: on order, with the Material Request and the day its row asks the goods for. It cannot say yet that its customers are told", (alone[1], early))

        with as_the("buyer"):
            wanted = frappe.get_doc("Material Request", request.material_request)
            wanted.submit()
            keep()
        late = at_the_door(shop, **{**line, "quantity": 7, "customers": 6})
        frappe.db.rollback()
        request.reload()
        seen = (late[1], request.quantity, request.customers, asked_on(wanted.name), at_the_door(shop, "status", request_id=number)[1])
        right = ({**took, "changed": False, "why": "ordered"}, 5, 4, (False, [(code, 5)]), where)
        check(seen == right, "the buyer submits the Material Request, and two more customers join: the shop is answered changed false, why ordered, and neither the line nor the submitted request moves", late)

        order = ordered_for(wanted, SUPPLIERS[0], 50)
        received(order, 5)
        to_the_shelf(code, 5)
        marked = round_of_the_minute()
        request.reload()
        seen = (marked, request.status, to_tell() - to_ring, at_the_door(shop, "status", request_id=number))
        right = ([request.name], "Arrived, the shop tells its customers", 0, (200, {"status": "arrived"}))
        check(seen == right, "the buyer orders, the five kettles come, are checked and moved to the shelf: within the minute the line says Arrived, the shop tells its customers. Nobody here is given anyone to tell, and the shop reads arrived", seen)

        done = at_the_door(shop, "told", request_id=number)
        again = at_the_door(shop, "told", request_id=number)
        after = at_the_door(shop, **{**line, "quantity": 9, "customers": 8})
        frappe.db.rollback()
        request.reload()
        seen = (done, again, request.status, request.told_by, bool(request.told_on), after[1])
        right = ((200, {"status": "told"}), (200, {"status": "told"}), TOLD, login(shop), True, {**took, "changed": False, "why": "finished"})
        check(seen == right, "the shop tells its four customers and says so: the line is finished, with the shop's login and the time. Said again it answers the same, and new numbers are answered with finished", seen)

    phone, email = f"024{time.time_ns() % 10**7:07d}", f"akua.{frappe.generate_hash(length=6)}@example.test"
    hers = asks(item="J-GLOVE", quantity=1, customer_name="Akua Erasetest", phone=phone, email=email, town="Tema", note=f"Ring Akua on {phone} after five")
    shared = asks(item="J-GLOVE", quantity=1, customer_name="Kojo Neighbour", phone=phone)
    told = [refused_to("manager", lambda: erasing.look(ASK, hers.name))]
    with as_the("system"):
        shown = erasing.look(ASK, hers.name)
    told.append(refused_to("system", lambda: erasing.erase(ASK, hers.name, shown["seen"], "ERASE")))
    hers.reload()
    seen = ("Only a System Manager" in told[0], [row["name"] for row in shown["requests"]], "still open" in told[1], hers.customer_name)
    check(seen == (True, [hers.name], True, "Akua Erasetest"), "a customer who gave her name, phone and email asks to be erased. A PIM Manager may not look; a System Manager is shown her request, and nothing is erased while it is still open", told[1][:150])
    with as_the("sales"):
        customer_requests.customer_told(hers.name)
        keep()
    with as_the("system"):
        shown = erasing.look(ASK, hers.name)
        wrong = refused(lambda: erasing.erase(ASK, hers.name, shown["seen"], "erase"))
        counted = erasing.erase(ASK, hers.name, shown["seen"], "ERASE")["words"]
        keep()
    hers.reload()
    shared.reload()
    gone = not any(word in (hers.note or "") for word in ("Akua", phone, email)) and "after five" in (hers.note or "")
    seen = ("Type ERASE" in wrong, (hers.customer_name, hers.phone, hers.email, hers.town), gone, (hers.item, hers.quantity, hers.status), bool(hers.details_erased_on))
    check(seen == (True, (None, None, None, None), True, ("J-GLOVE", 1, TOLD), True), "the sales person tells her and presses Customer Told. The System Manager types ERASE: her request loses the name, phone, email and town, also in its note, and keeps what was asked for and where it stands", (counted, hers.note))
    seen = ([row["name"] for row in shown["maybe_requests"]], shared.customer_name, shared.phone)
    check(seen == ([shared.name], "Kojo Neighbour", phone), "a neighbour's request that shares only her phone number is named on the page and left as it is", shown["maybe_words"])
    told = refused_to("system", lambda: erasing.look(ASK, request.name))
    check("names no customer" in told, "the line the shop added up names nobody: there is nothing to erase on it, and the page says so", told)
    with as_the("sales"):
        customer_requests.close_without_goods(shared.name, "Written down for the journeys")
        keep()


def on_the_draft(name, code):
    """How many of these goods a Material Request asks for while it is a draft: nought when it asks for none, is
    no longer a draft, or is gone."""
    return flt(frappe.db.get_value("Material Request Item", {"parent": name, "item_code": code, "docstatus": 0}, "stock_qty"))


def said_on(doctype, name):
    """What the store app wrote on a record for a person, oldest first, in plain words."""
    about = {"reference_doctype": doctype, "reference_name": name, "comment_type": "Comment"}
    return [frappe.utils.strip_html(words) for words in frappe.get_all("Comment", filters=about, pluck="content", order_by="creation")]


@journey
@orders_and_receipts_first()
def a_shops_line_ends_another_way():
    """Three lines an online shop added up for its own customers, which do not end as planned. The first is taken back
    with quantity 0 while its kettles are still on a draft. The second is ordered, and only three of its five kettles
    come at first: the shop serves its customers from those and finishes the line itself, and the two that come later
    are stock like any other. For the third no order is made: three kettles are bought at the market, the shop finishes
    the line, and the buyer is told on the Material Request, which still asks for them."""
    from cetech_commerce_bridge import customer_requests

    code = "J-KETTLE"
    nothing_is_coming(code)
    to_ring = to_tell()
    with a_shops_door() as (shop, code_of):
        number = f"line_{frappe.generate_hash(length=8)}"
        line = {"request_id": number, "sku": code_of(code), "missing": "sold_out", "quantity": 4, "customers": 3}
        first = at_the_door(shop, **line)
        frappe.db.rollback()  # to see what the web server wrote
        request = frappe.get_doc(ASK, first[1]["reference"]) if first[0] == 200 else frappe._dict()
        draft_of_it, took = request.material_request, {"received": True, "reference": request.name}
        seen = (first[0], request.status, on_the_draft(draft_of_it, code))
        check(seen == (200, ON_A_REQUEST, 4), "an online shop sends one line for three customers who want four kettles: they join a draft Material Request", seen)
        hers = f"ask_{frappe.generate_hash(length=8)}"
        named = at_the_door(shop, request_id=hers, customer_name="Efua Named", phone="0200000003", sku=code_of("J-GLOVE"), quantity=1)
        not_the_shops = at_the_door(shop, request_id=hers, quantity=0)
        back = at_the_door(shop, **{**line, "quantity": 0})
        again = at_the_door(shop, **{**line, "quantity": 0})
        never_sent = at_the_door(shop, request_id=f"{number}_x", quantity=0)
        frappe.db.rollback()
        request.reload()
        seen = (back, again[1], request.status, on_the_draft(draft_of_it, code), at_the_door(shop, "status", request_id=number), never_sent[0], "has sent no line with that request_id" in str(never_sent[1]))
        right = ((200, {**took, "changed": True}), {**took, "changed": False, "why": "finished"}, CLOSED, 0, (200, {"status": "closed"}), 417, True)
        check(seen == right, "none of the three wants a kettle any more, and the shop sends the line again with quantity 0: the line is closed without goods, its four kettles are off the draft, and the shop reads closed. Sent once more it is answered finished, and a number never sent is refused in words", (seen, request.closed_why, never_sent[1]))
        stands_as = frappe.db.get_value(ASK, named[1]["reference"], "status") if named[0] == 200 else None
        seen = (named[0], not_the_shops[0], "names a customer: CETECH's staff close it" in str(not_the_shops[1]), stands_as not in (None, CLOSED))
        check(seen == (200, 417, True, True), "a request the shop sent with a customer's name is not the shop's to take back: quantity 0 is refused in words, and the request stands for CETECH's staff", not_the_shops)
        if named[0] == 200:
            with as_the("sales"):
                customer_requests.close_without_goods(named[1]["reference"], "Written down for the journeys")
                keep()

        number = f"line_{frappe.generate_hash(length=8)}"
        line = {"request_id": number, "sku": code_of(code), "missing": "sold_out", "quantity": 5, "customers": 4}
        first = at_the_door(shop, **line)
        frappe.db.rollback()
        request = frappe.get_doc(ASK, first[1]["reference"]) if first[0] == 200 else frappe._dict()
        with as_the("buyer"):
            wanted = frappe.get_doc("Material Request", request.material_request)
            wanted.submit()
            keep()
        too_late = at_the_door(shop, **{**line, "quantity": 0})
        early = at_the_door(shop, "told", request_id=number)
        frappe.db.rollback()
        request.reload()
        seen = (too_late[1], request.status, early[0], "ordered and none of them has come yet" in str(early[1]))
        right = ({"received": True, "reference": request.name, "changed": False, "why": "ordered"}, ON_A_REQUEST, 417, True)
        check(seen == right, "a second line, five kettles for four customers, and the buyer submits its Material Request. Taken back now, the shop is answered changed false, why ordered, and the line stays. It cannot say that its customers are told while no kettle has come", (too_late[1], early[1]))

        order = ordered_for(wanted, SUPPLIERS[0], 50)
        received(order, 3)
        to_the_shelf(code, 3)
        marked = round_of_the_minute()
        request.reload()
        where = at_the_door(shop, "status", request_id=number)
        seen = (request.name in (marked or []), request.status, where[0], (where[1] or {}).get("status"), shelf(code))
        check(seen == (False, ON_A_REQUEST, 200, "on_order", 3), "the buyer orders five and the supplier sends three: they are checked and moved to the shelf. The line is not marked as arrived, because not all of its kettles are here, and the shop still reads on order", (marked, where))

        done = at_the_door(shop, "told", request_id=number)
        again = at_the_door(shop, "told", request_id=number)
        frappe.db.rollback()
        request.reload()
        note = " ".join(said_on(ASK, request.name))
        seen = (done, again, request.status, request.told_by, "although not all 5 pieces of this line had come: 3 are free at Stores - CB now" in note, to_tell() - to_ring)
        right = ((200, {"status": "told"}), (200, {"status": "told"}), TOLD, login(shop), True, 0)
        check(seen == right, "the shop serves its customers from the three and says that they are told: the line is finished, with the shop's login, and says that not all five had come and that three are free. Said again it answers the same, and nobody here is given anyone to tell", (seen, note[-260:]))
        for_the_buyer = [words for words in said_on("Material Request", wanted.name) if "finished this line" in words]
        seen = (for_the_buyer, tuple(flt(pieces) for pieces in frappe.db.get_value("Purchase Order Item", {"parent": order.name, "item_code": code}, ["qty", "received_qty"])), customer_requests.coming_pieces(code, SHOP))
        check(seen == ([], (5, 3), 2), "the Material Request asks for nothing more, all five are on the Purchase Order, so it gets no comment. The two kettles the supplier still owes stay on that order, and ERPNext counts them as on order", seen)

        after = asks(item=code, quantity=4, customer_name="Yaw Next")
        seen = (after.status, after.material_request not in (None, wanted.name), on_the_draft(after.material_request, code))
        check(seen == (ON_A_REQUEST, True, 2), "the next customer wants four kettles: the two that are still on order count for him, and only two more are asked for, on a new draft", seen)
        with as_the("sales"):
            customer_requests.close_without_goods(after.name, "Written down for the journeys")
            keep()
        received(order, 2)
        to_the_shelf(code, 2)
        marked = round_of_the_minute()
        request.reload()
        later = asks(item=code, quantity=2, customer_name="Adwoa Later")
        seen = (request.name in (marked or []), request.status, shelf(code), later.status)
        check(seen == (False, TOLD, 5, "In stock, tell the customer"), "the last two kettles come a week later: the finished line stays finished, nobody is rung for it, and the five on the shelf are stock like any other, which the next customer is told at once", (marked, later.status))
        with as_the("sales"):
            customer_requests.close_without_goods(later.name, "Written down for the journeys")
            keep()

        nothing_is_coming(code)  # the kettles of the line before are written off: we have none again
        number = f"line_{frappe.generate_hash(length=8)}"
        line = {"request_id": number, "sku": code_of(code), "missing": "sold_out", "quantity": 5, "customers": 2}
        first = at_the_door(shop, **line)
        frappe.db.rollback()
        request = frappe.get_doc(ASK, first[1]["reference"]) if first[0] == 200 else frappe._dict()
        with as_the("buyer"):
            wanted = frappe.get_doc("Material Request", request.material_request)
            wanted.submit()
            keep()
        with as_the("accounts"):
            bill = cash_bill(MARKET, code, 3, 40)
            bill.insert()
            keep()
        inspected(bill)
        with as_the("accounts"):
            bill.reload()
            bill.submit()
            keep()
        marked = round_of_the_minute()
        done = at_the_door(shop, "told", request_id=number)
        frappe.db.rollback()
        request.reload()
        for_the_buyer = [words for words in said_on("Material Request", wanted.name) if "finished this line before all its goods had come" in words]
        said = " ".join(for_the_buyer)
        seen = (request.name in (marked or []), shelf(code), done, request.status, len(for_the_buyer), "5 of J-KETTLE are still asked for here" in said, "stop it (the button Stop)" in said, customer_requests.coming_pieces(code, SHOP))
        right = (False, 3, (200, {"status": "told"}), TOLD, 1, True, True, 0)
        check(seen == right, "a third line of five, and no order is made: three kettles are bought at the market for cash, and the shop serves its customers from them and finishes the line. This time the Material Request still asks for all five, so the buyer is told there, once: the shop finished the line, stop it if nothing more is to be bought. The store app no longer counts its kettles as on the way", (seen, said))
        with as_the("buyer"):
            frappe.get_doc("Material Request", wanted.name).update_status("Stopped")
            keep()

    after = asks(item=code, quantity=4, customer_name="Yaw Next")
    seen = (frappe.db.get_value("Material Request", wanted.name, "status"), after.status, after.material_request not in (None, wanted.name), on_the_draft(after.material_request, code))
    check(seen == ("Stopped", ON_A_REQUEST, True, 4), "the buyer stops that Material Request, as its comment says. The next customer wants four kettles, with three on the shelf: all four are asked for afresh, on a new draft", seen)
    with as_the("sales"):
        customer_requests.close_without_goods(after.name, "Written down for the journeys")
        keep()


# Orders the customer collects, and paid orders that submit themselves
# ---------------------------------------------------------------------


@contextmanager
def a_system_manager_sets(store=STORE, **asked):
    """Boxes on a shop's connection as a System Manager sets them for what follows. Afterwards they are as they
    were, as on every shop that has not asked for them."""
    was = frappe.db.get_value("Bridge Store Connection", store, list(asked), as_dict=True)
    with as_the("system"):
        connection_set(store, **asked)
    try:
        yield
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        connection_set(store, **was)


@contextmanager
def listening():
    """What the real Medusa answers the store app while this lasts: everything the store app's key asks that
    changes an order, with the status and the words of the answer. Nothing is changed on the way."""
    heard, ask = [], requests.request

    def overheard(method, url, **how):
        answer = ask(method, url, **how)
        if method == "POST" and how.get("auth") and "/admin/orders/" in url:
            heard.append(frappe._dict(asked=url.rsplit("/", 1)[-1], sent=how.get("json"), status=answer.status_code, said=answer.text))
        return answer

    requests.request = overheard
    try:
        yield heard
    finally:
        requests.request = ask


def a_checked_delivery_set_up():
    """The shop's delivery set-up that counts and holds a pick-up choice of Medusa's own: the one an earlier journey
    left, or else a new one, read from the shop by a PIM Manager and checked by that person."""
    from cetech_commerce_bridge import delivery_setup
    from cetech_commerce_bridge.medusa import delivery_choices

    for name in delivery_setup.counting_setups(STORE):
        if frappe.db.exists(delivery_setup.CHOICE, {"parent": name, "kind": "Pick-up", "shop_reference": ("is", "set")}):
            return name
    for name in frappe.get_all(SETUP, filters={"external_instance": STORE}, pluck="name"):  # half done by an earlier run
        frappe.delete_doc(SETUP, name)
    with as_the("manager"):
        setup = frappe.get_doc({"doctype": SETUP, "external_instance": STORE, "country": "Ghana"})
        setup.append("choices", {"title": "Brought to your door in Accra", "kind": "Delivery", "promise": "Next working day"})
        setup.insert()
        delivery_choices.read_choices(setup.name)
        setup.reload()
        for row in setup.choices:
            row.promise = row.promise or "As the shop says at the checkout"
        setup.save()
        delivery_setup.confirm(setup.name)
        keep()
    return setup.name


def store_order(order_id):
    """The one store order of a Medusa order, as it stands now."""
    (row,) = store_orders(order_id)
    return frappe.get_doc("Bridge Store Order", row.name)


def told_the_store(order_id, about="order.pickup.%"):
    """What the send list holds for an order: for each change its kind, where it stands, and the line for a person."""
    about = {"external_instance": STORE, "operation": ("like", about), "business_key": ("like", f"%{order_id}%")}
    rows = frappe.get_all("Bridge Outgoing Change", filters=about, fields=["name", "operation", "status", "last_error_code", "last_error"], order_by="creation")
    return [frappe._dict(row) for row in rows]


def offered_on_its_page(name):
    """The buttons the page of a store order offers this login."""
    from cetech_commerce_bridge import simple

    return [button["action"] for button in simple.order(name)["next"]["buttons"]]


def waiting_to_be_collected():
    """Orders and Shops, Waiting to be collected, as a sales person sees it: {store order: what its row says}."""
    from cetech_commerce_bridge import simple

    with as_the("sales"):
        group = next((group for group in simple.home()["groups"] if group["key"] == "collect"), None)
    if not group:  # the line is not shown for none
        return {}, 0
    return {row["name"]: row["state"]["label"] for row in group["rows"]}, group["count"]


@journey
def an_order_the_customer_collects():
    """One shopper orders gloves to collect at the shop, another has gloves brought. Ready to Collect is offered for
    the first alone, and only once its Sales Order is submitted. The press writes the last day and makes the
    fulfilment at the real Medusa; the Delivery Note at the counter makes no second one. What Medusa answers is
    written down word for word, and after each step the goods a shopper can still buy are counted."""
    from cetech_commerce_bridge import collection
    from cetech_commerce_bridge.medusa.client import COLLECT_BY, READY_TO_COLLECT
    from cetech_commerce_bridge.sending import outbox
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    a_checked_delivery_set_up()
    code = sku("J-GLOVE")
    send_stock()
    stocked, held, offered = medusa.levels(code)
    on_shelf = shelf("J-GLOVE")
    collects = medusa.order([(code, 2)], delivery="Pick up")
    brought = medusa.order([(code, 1)], delivery="Next-day")
    read_orders()
    send_stock()
    hers, his = store_order(collects["id"]), store_order(brought["id"])
    seen = (collection.is_pick_up(hers), collection.is_pick_up(his), medusa.levels(code))
    check(seen == (True, False, (stocked, held + 3, offered - 3)), "two gloves are ordered to collect and one to be brought: the shop's record says which, Medusa holds three, and three fewer can be bought", seen)

    with as_the("sales"):
        stands, buttons = collection.standing(hers), offered_on_its_page(hers.name)
    told = refused_to("sales", lambda: collection.ready_to_collect(hers.name))
    seen = (stands["open"], "ready_to_collect" in buttons, "still a draft" in told)
    check(seen == (False, False, True), "while its Sales Order is a draft, Ready to Collect is not offered, and the page says when it will be", stands["words"])
    with as_the("sales"):
        for order in (hers, his):
            frappe.get_doc("Sales Order", order.sales_order).submit()
        keep()
        offer = ("ready_to_collect" in offered_on_its_page(hers.name), "ready_to_collect" in offered_on_its_page(his.name), collection.standing(his))
    told = refused_to("sales", lambda: collection.ready_to_collect(his.name))
    seen = (*offer, "does not say that the customer collects" in told)
    check(seen == (True, False, None, True), "the sales person submits both Sales Orders: Ready to Collect is offered for the order that is collected, and not for the one that is brought", told[:110])
    with as_the("manager"):
        stands, buttons = collection.standing(hers), offered_on_its_page(hers.name)
    told = refused_to("manager", lambda: collection.ready_to_collect(hers.name))
    seen = (stands["offer"], "ready_to_collect" in buttons, "change Sales Orders" in told)
    check(seen == (False, False, True), "a PIM Manager reads the order and neither changes Sales Orders nor makes Delivery Notes: the page says who presses, and the press is refused", stands["words"])
    # The owner, 26 Dec 2026: whoever packs the order may say it is ready too. A storekeeper may not read the store
    # order, so the press names the order's Sales Order.
    on_shelf_then = shelf("J-GLOVE")
    with as_the("storekeeper"):
        reads = frappe.has_permission("Bridge Store Order", "read", doc=hers.name)
        pressed = collection.ready_to_collect(sales_order=hers.sales_order)
        keep()
    hers.reload()
    seen = (bool(reads), hers.ready_to_collect_by, bool(pressed.get("message")), shelf("J-GLOVE") - on_shelf_then)
    check(seen == (False, login("storekeeper"), True, 0), "the storekeeper, who may not read the store order, presses Ready to Collect by its Sales Order: the order keeps who pressed, and nothing moves on the shelf", seen)
    with as_the("storekeeper"):
        back = collection.not_ready_after_all(sales_order=hers.sales_order)
        keep()
    hers.reload()
    seen = (hers.ready_to_collect_by, hers.ready_to_collect_on, hers.collect_by, bool(back.get("message")))
    check(seen == (None, None, None, True), "the storekeeper takes it back with Not Ready After All, while no shop was told: the order waits to be made ready again", seen)
    send_stock()
    check(medusa.levels(code) == (stocked, held + 3, offered - 3), "the submitted orders hold the goods in ERPNext instead: the same can be bought", medusa.levels(code))

    last_day, waited = str(add_days(today(), 3)), waiting_to_be_collected()[1]
    with a_system_manager_sets(days_kept_for_collection=3, tell_store_ready_to_collect=1):
        with as_the("sales"):
            pressed = collection.ready_to_collect(hers.name)
            keep()
        again = refused_to("sales", lambda: collection.ready_to_collect(hers.name))
        hers.reload()
        seen = (pressed["collect_by"], str(hers.collect_by), hers.ready_to_collect_by, "already marked ready" in again)
        check(seen == (last_day, last_day, login("sales"), True), "the shop keeps goods three days: the sales person presses Ready to Collect, the order keeps who and when and its last day, and a second press is refused", pressed["message"])
        rows, count = waiting_to_be_collected()
        seen = (count - waited, rows.get(hers.name))
        check(seen == (1, f"Collect by {frappe.utils.format_date(last_day, 'd MMM yyyy')}"), "Orders and Shops shows it under Waiting to be collected, with its last day", seen)

        key = f"pickup-ready:{collects['id']}:{hers.name}"
        with listening() as heard:
            send()
        answer = heard[0] if heard else frappe._dict(status=None, sent={}, said="{}")
        made = (json.loads(answer.said).get("order") or {}).get("fulfillments") or [{}]
        (change,) = told_the_store(collects["id"]) or [frappe._dict()]
        seen = (len(heard), answer.asked, answer.status, answer.sent.get("metadata"), change.status)
        right = (1, "fulfillments", 200, {READY_TO_COLLECT: key, COLLECT_BY: last_day}, "Sent")
        check(seen == right, "the shop is told when an order is ready: at the press the store app makes one fulfilment at the real Medusa, with its mark and the last day, and Medusa answers 200", (answer.status, answer.sent))
        kept = {field: made[-1].get(field) for field in ("id", "packed_at", "shipped_at", "delivered_at", "requires_shipping", "shipping_option_id", "metadata")}
        state, parcels = medusa.parcels(collects["id"])
        seen = (state, len(parcels), parcels[0]["metadata"] if parcels else None, bool(kept["packed_at"]), kept["delivered_at"])
        check(seen == ("fulfilled", 1, {READY_TO_COLLECT: key, COLLECT_BY: last_day}, True, None), f"Medusa's answer and the order read again both hold the fulfilment with metadata.{COLLECT_BY}: packed, not delivered", kept)
        send_stock()
        seen = (medusa.levels(code), shelf("J-GLOVE") - on_shelf)
        check(seen == ((stocked - 2, held + 1, offered - 3), 0), "the fulfilment took two off Medusa's stock and off its hold at once, the goods still stand on our shelf, and the store app's next figure is lower by those two: the same can be bought", seen)

        with listening() as heard:
            with as_the("sales"):
                notes = [submitted(make_delivery_note(order.sales_order)) for order in (hers, his)]
            send()
        about = {line.asked: line for line in heard}
        state, parcels = medusa.parcels(collects["id"])
        other = medusa.parcels(brought["id"])[1]
        seen = ([note.docstatus for note in notes], len(parcels), [list(parcel["metadata"]) for parcel in other], sorted(about))
        right = ([1, 1], 1, [["erpnext_delivery_note"]], ["fulfillments", "mark-as-delivered"])
        check(seen == right, "both are handed over with a Delivery Note: the order that was made ready gets no second fulfilment and is marked delivered instead, the other gets its fulfilment as before", seen)
        answer = about.get("mark-as-delivered") or frappe._dict(status=None, said="")
        collected = next((row for row in told_the_store(collects["id"]) if row.operation == "order.pickup.collected"), frappe._dict())
        if answer.status == 200:
            seen = (collected.status, state)
            check(seen == ("Sent", "delivered"), "Medusa lets the store app's key mark the order delivered: it shows as collected there", answer.said[:300])
        else:
            plain = collected.last_error or ""
            seen = (answer.status, collected.status, collected.last_error_code, "did not let the store app's key mark the order as collected" in plain, "Nothing changed" in plain, state)
            check(seen == (403, "Needs Attention", "http_403", True, True, "fulfilled"), "Medusa refuses the store app's key the mark, 403: the Delivery Note is not stopped, and the refusal is one plain line on the send list for a person", (answer.said, plain))
            medusa.staff(f"orders/{collects['id']}/fulfillments/{parcels[0]['id']}/mark-as-delivered", "POST", {})
            # A refused change stands at Needs Attention, where the page offers Try again now and Cancel this change.
            check("Try again now" in plain and plain.endswith("nothing is sent twice.") and "It arrived" not in plain, "that line names a step the page offers there: mark it in Medusa by hand, then Try again now", plain[-260:])
            with as_the("manager"):
                outbox.try_again(collected.name, "Marked as picked up in Medusa")
                keep()
            send()
            seen = (told_the_store(collects["id"], "order.pickup.collected")[0].status, medusa.parcels(collects["id"])[0])
            check(seen == ("Sent", "delivered"), "marked by hand at Medusa, the line is settled and nothing is sent twice: Medusa shows the order as delivered", seen)
        send_stock()
        with as_the("sales"):
            stands = collection.standing(store_order(collects["id"]))
        seen = (medusa.levels(code), shelf("J-GLOVE") - on_shelf, hers.name in waiting_to_be_collected()[0], "handed over" in stands["words"])
        check(seen == ((stocked - 3, held, offered - 3), -3, False, True), "the goods have left the shelf and the Sales Orders let go of them: the same can be bought, and the order no longer waits to be collected", seen)
    seen = frappe.db.get_value("Bridge Store Connection", STORE, ["days_kept_for_collection", "tell_store_ready_to_collect"])
    check(seen == (0, 0), "the two boxes on the connection are as they were", seen)


def collected_at_medusa(order_id):
    """The mark that an order was collected, seen through at the real Medusa. Where Medusa refuses the store app's
    key the mark, shop staff mark it there by hand and a PIM Manager presses Try again now, as the line on the
    send list says. Where the change stands in the end, how far Medusa says the order has got, and how the change
    stood first."""
    from cetech_commerce_bridge.sending import outbox

    collected = next((row for row in told_the_store(order_id) if row.operation == "order.pickup.collected"), None)
    if not collected:
        return None, medusa.parcels(order_id)[0], None
    first = (collected.status, collected.last_error_code)
    if first == ("Needs Attention", "http_403"):
        medusa.staff(f"orders/{order_id}/fulfillments/{medusa.parcels(order_id)[1][0]['id']}/mark-as-delivered", "POST", {})
        with as_the("manager"):
            outbox.try_again(collected.name, "Marked as picked up in Medusa")
            keep()
        send()
    return told_the_store(order_id, "order.pickup.collected")[0].status, medusa.parcels(order_id)[0], first


@journey
def an_order_past_its_last_day_to_collect():
    """Two shoppers each order a glove to collect, and both orders are made ready at a shop that keeps goods two
    days. The days go by and nobody comes. Nothing happens by itself. One customer comes late after all and is
    handed her glove. The other never comes: a sales person cancels the Sales Order and is told what to do at the
    shop, shop staff do it at the real Medusa, the glove can be bought again, and the order is settled by hand."""
    from cetech_commerce_bridge import collection, simple
    from cetech_commerce_bridge.woocommerce.orders import deal_with
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note
    from frappe.utils import add_to_date, format_date, now_datetime

    def first_page():
        """Waiting to be collected, as a sales person sees it: each row's order, label and reason, the count and the note."""
        with as_the("sales"):
            group = next((group for group in simple.home()["groups"] if group["key"] == "collect"), None) or {"rows": [], "count": 0}
        return [(row["name"], row["state"]["label"], row.get("why")) for row in group["rows"]], group["count"], group.get("note") or ""

    a_checked_delivery_set_up()
    code = sku("J-GLOVE")
    send_stock()
    stocked, held, offered = medusa.levels(code)
    on_shelf, waited = shelf("J-GLOVE"), first_page()[1]
    comes_late, never_comes = (medusa.order([(code, 1)], delivery="Pick up") for _ in range(2))
    read_orders()
    late, never = store_order(comes_late["id"]), store_order(never_comes["id"])
    with a_system_manager_sets(days_kept_for_collection=2, tell_store_ready_to_collect=1):
        with as_the("sales"):
            for order in (late, never):
                frappe.get_doc("Sales Order", order.sales_order).submit()
            keep()
            for order in (late, never):
                collection.ready_to_collect(order.name)
            keep()
        send()
        send_stock()
        rows, count, _note = first_page()
        labels = {name: label for name, label, _why in rows}
        by = f"Collect by {format_date(add_days(today(), 2), 'd MMM yyyy')}"
        seen = (count - waited, labels.get(late.name), labels.get(never.name), [medusa.parcels(order["id"])[0] for order in (comes_late, never_comes)], medusa.levels(code))
        right = (2, by, by, ["fulfilled", "fulfilled"], (stocked - 2, held, offered - 2))
        check(seen == right, "two shoppers each order a glove to collect, and both orders are made ready at a shop that keeps goods two days: both wait with their last day, and the real Medusa holds a fulfilment for each", seen)

        # The days go by. A journey cannot wait for them, so it writes both orders back, as if they had: one made
        # ready five days ago, with its last day three days ago, the other three days ago, with its last day yesterday.
        for order, ago in ((never, 5), (late, 3)):
            frappe.db.set_value("Bridge Store Order", order.name, {"ready_to_collect_on": add_to_date(now_datetime(), days=-ago), "collect_by": add_days(today(), 2 - ago)})
        keep()
        rows, count, note = first_page()
        place = {name: index for index, (name, _label, _why) in enumerate(rows)}
        ours = [(label, why) for name, label, why in rows if name in (never.name, late.name)]
        days = [format_date(add_days(today(), 2 - ago), "d MMM yyyy") for ago in (5, 3)]
        seen = (place.get(never.name, 99) < place.get(late.name, -1), ours, "past their last day to collect" in note)
        right = (True, [("Past its last day", f"Past its last day to collect, {day}.") for day in days], True)
        check(seen == right, "the days go by and nobody comes (the journey writes both orders back, as if they had): Orders and Shops puts both first, the one that is late longest before the other, each named Past its last day with that day, and counts them in its note", (seen, note))
        with as_the("sales"):
            stands, buttons = collection.standing(store_order(never_comes["id"])), offered_on_its_page(never.name)
        words = stands["words"] or ""
        seen = (stands["late"], stands["waits"], "that day has passed. Nothing happens by itself: phone the customer, then decide what becomes of the order." in words, "ask the shop" in words, "not_ready_after_all" in buttons)
        check(seen == (True, True, True, False, True), "the order's own page says that its last day has passed and what to do: phone the customer, then decide. It does not say to ask the shop, because this shop's last day is counted here", words)

        round_of_the_minute()
        round_of_five_minutes()
        read_orders()
        send()
        send_stock()
        kept = [(state, len(found), found[0].get("canceled_at") if found else "none") for state, found in (medusa.parcels(order["id"]) for order in (comes_late, never_comes))]
        seen = ([frappe.db.get_value("Sales Order", order.sales_order, "docstatus") for order in (late, never)], kept, first_page()[1] - waited, shelf("J-GLOVE") - on_shelf, medusa.levels(code))
        right = ([1, 1], [("fulfilled", 1, None)] * 2, 2, 0, (stocked - 2, held, offered - 2))
        check(seen == right, "nothing happens by itself: after the rounds of the minute and of five minutes, a reading of the orders, the send list and the stock figures, both Sales Orders stand, both orders still wait, Medusa keeps both fulfilments, and both gloves are still on our shelf and held", seen)

        with as_the("sales"):
            handed = submitted(make_delivery_note(late.sales_order))
        send()
        change, state, first = collected_at_medusa(comes_late["id"])
        with as_the("sales"):
            stands = collection.standing(store_order(comes_late["id"]))
        seen = (handed.docstatus, change, state, late.name in {name for name, _label, _why in first_page()[0]}, "handed over" in (stands["words"] or ""))
        check(seen == (1, "Sent", "delivered", False, True), "one customer comes a day late after all: her Delivery Note is submitted like any other, Medusa shows her order as collected, and it no longer waits", (first, seen))

        told = refused_to("sales", lambda: frappe.get_doc("Sales Order", never.sales_order).cancel())
        keep()
        words = (said_on("Bridge Store Order", never.name) or [""])[-1]
        with as_the("sales"):
            stands = collection.standing(store_order(never_comes["id"]))
        state, found = medusa.parcels(never_comes["id"])
        seen = (told, "has now been cancelled. Nothing was changed at the shop." in words, "in Medusa, cancel that fulfilment of the order first" in words, never.name in {name for name, _label, _why in first_page()[0]}, "cancelled or closed, so there is nothing to hand over" in (stands["words"] or ""), state, found[0].get("canceled_at") if found else "none")
        right = ("", True, True, False, True, "fulfilled", None)
        check(seen == right, "the other customer never comes, and the sales person cancels the Sales Order: the store order says in words what to do at the shop, the order no longer waits to be collected, and nothing is cancelled at Medusa on a guess", words)
        send_stock()
        seen = (shelf("J-GLOVE") - on_shelf, medusa.levels(code))
        check(seen == (-1, (stocked - 1, held, offered - 1)), "her glove was never handed over: it is free on our shelf again, and the store app's next figure lets a shopper buy it", seen)

        medusa.staff(f"orders/{never_comes['id']}/fulfillments/{found[0]['id']}/cancel", "POST", {})
        medusa.staff(f"orders/{never_comes['id']}/cancel", "POST", {})
        read_orders()
        send()
        send_stock()
        at_the_shop = medusa.staff(f"orders/{never_comes['id']}", fields="id,status")["order"]["status"]
        after = store_order(never_comes["id"])
        with as_the("sales"):
            buttons = offered_on_its_page(after.name)
        words = after.problem or ""
        seen = (at_the_shop, medusa.levels(code), after.intake_state, "is already cancelled, so nothing is left to cancel here" in words, "Cancel or change the Sales Order" in words, "deal_with" in buttons)
        right = ("canceled", (stocked - 1, held, offered - 1), PERSON, True, False, True)
        check(seen == right, "shop staff do at the real Medusa what the store order said, the fulfilment first and then the order, and Medusa lets them. The next reading finds the order cancelled there, and the store order asks for nothing that is done already: its Sales Order is cancelled, a payment is seen to if one was booked, then Dealt With by Hand. One glove fewer can be bought than at the start, the one that was collected", (seen, words))
        with as_the("sales"):
            deal_with(after.name, "Never collected: Sales Order cancelled, and the order cancelled at the shop")
            keep()
        seen = (store_order(never_comes["id"]).intake_state, never.name in {name for name, _label, _why in first_page()[0]})
        check(seen == ("Dealt With by Hand", False), "the sales person presses Dealt With by Hand and says what was done: the order is settled and waits for nobody", seen)
    seen = frappe.db.get_value("Bridge Store Connection", STORE, ["days_kept_for_collection", "tell_store_ready_to_collect"])
    check(seen == (0, 0), "the two boxes on the connection are as they were", seen)


BY_ITSELF, LEFT_TO_A_PERSON = "Submitted by the Store App", "Left for a Person"
PAID_ORDERS_JOB = f"bridge-paid-orders-{STORE}"


def round_of_five_minutes():
    """What the scheduler does every five minutes for paid orders: it names a job for each shop that is ticked and
    has a draft to look at, and a worker does the job. No worker runs on the practice system, so the job is taken
    off the queue and done here. Whether a job was named, and what it counted."""
    from cetech_commerce_bridge import paid_orders
    from frappe.utils.background_jobs import get_job

    paid_orders.submit_due_stores()
    job = get_job(PAID_ORDERS_JOB)
    if not job:
        return False, {}
    job.delete()
    counts = paid_orders.submit_for_store(STORE)
    keep()
    return True, {what: count for what, count in counts.items() if count}


def paid_with_paystack(goods, **how):
    """A shopper's order, paid through the pretend Paystack. Read by the store app, it has a draft Sales Order."""
    order = medusa.paid_by_paystack(goods, **how)[2][0]
    read_orders()
    return order


def by_itself(order_id):
    """Where a paid order stands: whether its Sales Order is a draft (0) or submitted (1), what the store order says
    became of submitting it by itself, and what the store app wrote about that in the Sales Order's activity."""
    order = store_order(order_id)
    if not order.sales_order:
        return None, order.self_submit_result or "", []
    about = {"reference_doctype": "Sales Order", "reference_name": order.sales_order, "comment_type": "Comment"}
    said = [frappe.utils.strip_html(text) for text in frappe.get_all("Comment", filters=about, pluck="content", order_by="creation")]
    said = [text for text in said if "by itself" in text or "Submitted by the store app" in text]
    return frappe.db.get_value("Sales Order", order.sales_order, "docstatus"), order.self_submit_result or "", said


@journey
def a_paid_order_submits_itself():
    """With Submit a Paid Order by Itself ticked on the shop's connection, the round of every five minutes submits
    the draft Sales Order of an order paid through the payment service, and says so in its activity. An order
    placed before the tick, one paid by hand at the shop and one not paid are left. A draft ERPNext refuses stays a
    draft with one plain comment, and is not tried again. An order whose goods are gone from the shelf is left for a
    person too: ERPNext itself would take its Sales Order and refuse only the Delivery Note."""
    from frappe.utils.background_jobs import get_job

    if stale := get_job(PAID_ORDERS_JOB):  # named by an earlier run that stopped half-way
        stale.delete()
    kettle = "J-KETTLE"
    nothing_is_coming(kettle)
    receive(kettle, 3, cost=50)
    send_stock()
    before = paid_with_paystack(lines(BULB=1), delivery="Next-day")
    named, counts = round_of_five_minutes()
    seen = (named, counts, by_itself(before["id"]))
    check(seen == (False, {}, (0, "", [])), "the box is unticked, as on every shop: a paid order's Sales Order stays a draft, and the round names no job", seen)

    told = refused_to("manager", lambda: connection_set(submit_paid_orders=1))
    with a_system_manager_sets(submit_paid_orders=1):
        since = frappe.db.get_value("Bridge Store Connection", STORE, "submit_paid_orders_from")
        check(bool(told) and bool(since), "a PIM Manager may not tick Submit a Paid Order by Itself, a System Manager does: the connection keeps the moment, Only Orders Placed From", since)

        refused_one = paid_with_paystack(lines(BULB=1), delivery="Next-day")
        draft_ = store_order(refused_one["id"]).sales_order
        customer = frappe.db.get_value("Sales Order", draft_, "customer")
        try:
            with as_the("sales"):
                frappe.get_doc("Customer", customer).update({"disabled": 1}).save()
                keep()
            named, counts = round_of_five_minutes()
        finally:
            frappe.db.rollback()
            frappe.set_user("Administrator")
            frappe.get_doc("Customer", customer).update({"disabled": 0}).save()
            keep()
        state, result, said = by_itself(refused_one["id"])
        seen = (named, counts, state, result, len(said), "ERPNext did not take the submit" in "".join(said))
        check(seen == (True, {LEFT_TO_A_PERSON: 1}, 0, LEFT_TO_A_PERSON, 1, True), "the customer was switched off in ERPNext meanwhile, so ERPNext refuses the submit: the draft stays a draft, with one plain comment that gives ERPNext's reason", said)

        paid = paid_with_paystack(lines(BULB=1), delivery="Next-day")
        last = paid_with_paystack([(sku(kettle), 1)], delivery="Next-day")
        by_hand = bought(BULB=1)
        unpaid = medusa.order(lines(BULB=1), "pp_momo_momo")
        read_orders()
        open_shift()
        till_sale({kettle: 3}, {"Cash": 450})
        named, counts = round_of_five_minutes()
        state, result, said = by_itself(paid["id"])
        entry = frappe.db.get_value("Payment Entry", store_order(paid["id"]).payment_entry, "docstatus")
        seen = (named, state, result, len(said), "paid in full" in "".join(said), entry)
        check(seen == (True, 1, BY_ITSELF, 1, True, 0), "an order paid through the payment service: within five minutes its Sales Order is submitted by the store app, the activity says so, and the payment is a draft for a person", said)
        state, result, said = by_itself(by_hand["id"])
        seen = (state, result, len(said), "taken by hand" in "".join(said))
        check(seen == (0, LEFT_TO_A_PERSON, 1, True), "an order whose money the shop's staff took by hand is left for a person, and the draft says why", said)
        seen = (by_itself(unpaid["id"]), by_itself(before["id"]), by_itself(refused_one["id"])[:2])
        right = ((None, "", []), (0, "", []), (0, LEFT_TO_A_PERSON))
        check(seen == right, "an order that is not paid has no Sales Order and is not looked at; the order placed before the tick is never touched; the refused one is not tried again", seen)
        state, result, said = by_itself(last["id"])
        sale = frappe.get_doc("Sales Order", store_order(last["id"]).sales_order)
        words = "".join(said)
        seen = (counts, shelf(kettle), state, result, len(said), "The goods are not all there" in words, kettle in words)
        right = ({BY_ITSELF: 1, LEFT_TO_A_PERSON: 2}, 0, 0, LEFT_TO_A_PERSON, 1, True, True)
        check(seen == right, "the last kettles were sold at the till after the shopper paid: ERPNext would take the Sales Order all the same and refuse only the Delivery Note, so the store app looks at the shelf first and leaves this one for a person, naming the warehouse, the Item and both numbers", said)

        named, counts = round_of_five_minutes()
        with as_the("sales"):
            person = frappe.get_doc("Sales Order", draft_)
            person.submit()
            keep()
        seen = (counts, [len(by_itself(order["id"])[2]) for order in (refused_one, by_hand)], person.docstatus)
        check(seen == ({}, [1, 1], 1), "the next round looks at none of them again and writes no second comment; a sales person submits the refused one once the customer is right again", seen)
        medusa.staff(f"orders/{last['id']}/cancel", "POST")
        sale.reload()
        if sale.docstatus == 1:  # a draft is left as the shop's cancelled order leaves it
            sale.cancel()
        keep()
    seen = frappe.db.get_value("Bridge Store Connection", STORE, ["submit_paid_orders", "submit_paid_orders_from"])
    check(seen == (0, None), "the box is unticked again, and the moment is gone with it", seen)


# Selling units in the PIM
# ------------------------


@journey
def a_picture_shows_the_carton():
    """Selling units in the PIM (D77). A brush is sold by the piece and by the carton of twelve, and both are offered
    in an online shop. The page advises a picture of the carton, and that stops nothing. An Editor says which picture
    shows the carton: other apps are then given that picture for the carton, and none for the piece."""
    from cetech_pim import api
    from cetech_pim.services import simple, unit_pictures
    from cetech_pim.tests import factories as pim

    title, carton = f"Journeys brush {frappe.generate_hash(length=5)}", "Carton of 12"
    words = {"short_description": "A brush for the floor.", "long_description": "Stiff bristles.\nA wooden back."}
    with a_pim_manager_sets(**PIM_MAKES_ITEMS):
        with as_the("editor"):
            product = simple.add_product(title, "j_tool")["name"]
            simple.save(product, {"product": {"primary_category": "j_tools", "no_manufacturer_model": 1, "owning_business": SHOP}, "text": words, "details": {"j_material": "Wood"}})
            failed = simple.add_versions(product, [{"values": {}, "erp_item": "", "label": ""}], "1 piece")["failed"]
            keep()
    with as_the("editor"):
        packed = simple.add_pack(product, carton, 12, pack_unit="Carton")
        page = simple.set_place(product, "medusa_cb", 1)
        keep()
    version = frappe.db.get_value("PIM SKU", {"product_model": product}, ["name", "erp_item"], as_dict=True) or frappe._dict()
    offers = dict(frappe.get_all("PIM Sellable Offer", filters={"sku": version.name}, fields=["display_label", "name"], as_list=True))
    ways = {row["label"]: row["key"] for row in page["picture_units"]}
    seen = (failed, packed["added"], packed["failed"], ways, sorted(offers))
    right = ([], 1, [], {"1 piece": "1", carton: "12 carton"}, ["1 piece", carton])
    check(seen == right, "an Editor adds a brush that is sold by the piece, and also by the carton of twelve, and offers it in the Matlao shop: the page knows the two ways it is sold, for the pictures", seen)

    # The pictures come as prepare.py gives the other goods theirs: the practice system has no picture store.
    pictures, files = {}, {}
    for shows, role in (("piece", "primary_image"), ("carton", "packaging_image")):
        files[shows] = pim.make_media_asset(f"{version.erp_item}_{shows}".lower().replace("-", "_"), f"{title}, the {shows}", source_type="External URL", external_url=f"https://example.com/{version.erp_item}-{shows}.jpg").name
        pictures[shows] = pim.make_product_media(product, files[shows], role).name
    keep()

    def stands():
        """The advice on the product's page about pictures, the marks on its two pictures, and what other apps are given."""
        with as_the("editor"):
            page = simple.product(product)
        marks = {row["product_media"]: [unit["label"] for unit in row["units"]] for row in page["pictures"]}
        given = api.selling_unit_pictures()
        advice = [row["text"] for row in page["worth"] if row["part"] == "pictures"]
        return advice, [marks.get(pictures[shows]) for shows in ("piece", "carton")], [given.get(offers.get(label)) for label in ("1 piece", carton)]

    seen = stands()
    right = ([f"Add a picture of {carton}, and press Pack on it to say so"], [[], []], [None, None])
    check(seen == right, "the product has two pictures, and neither says which way of selling it shows: the page advises a picture of the carton, which is sold online, and other apps are given no picture of a selling unit", seen[0])
    told = [refused_to("sales", lambda: unit_pictures.mark(pictures["carton"], [ways.get(carton)]))]
    told.append(refused_to("editor", lambda: unit_pictures.mark(pictures["carton"], ["144 pallet"])))
    check(bool(told[0]) and "not sold that way" in told[1], "a sales person may not mark a picture, and a way the product is not sold is refused", told)
    with as_the("editor"):
        unit_pictures.mark(pictures["carton"], [ways.get(carton)])
        keep()
    seen = stands()
    check(seen == ([], [[], [carton]], [None, [files["carton"]]]), "the Editor presses Pack on the picture of the carton: the advice is gone, and other apps are given that picture for the carton and none for the piece, which shows the product's pictures", seen)
    with as_the("editor"):
        unit_pictures.mark(pictures["carton"], [])
        keep()
    seen = stands()
    check(seen == right, "the mark is taken off again: the picture stands for every way the product is sold, and the advice is back", seen[0])


# Two companies sell one product
# ------------------------------

TORCH = "J-TORCH"  # CETECH Ghana's own; approved for the other company's web shop as well, and kept off it (prepare.py)
WHO_SELLS = ("medusa_sales_channel", "company", "sales_surface", "price_list")


def who_sells(rows, **boxes):
    """Who Sells in Each Shop on the practice shop's connection, with boxes beside it, as the signed-in person sets them."""
    connection = frappe.get_doc("Bridge Store Connection", STORE)
    connection.set("medusa_sellers", [dict(zip(WHO_SELLS, row, strict=True)) for row in rows])
    connection.update(boxes)
    connection.save()
    keep()


@contextmanager
def several_companies_may_sell(*rows):
    """Who Sells in Each Shop filled in, and Several Companies May Sell the Same Product ticked, by a System
    Manager. Afterwards the lines are gone and both boxes are unticked, as on every shop that has not asked."""
    with as_the("system"):
        who_sells(rows, several_sellers=1)
    try:
        yield
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        who_sells((), several_sellers=0, send_company_skus=0)


def sellers_at_medusa(on_sale):
    """Who Medusa is told sells one version in cedis, by the shop's name: the company's short word, the company, and
    its own SKU for the goods. None when Medusa holds no list for it, and {} when the list was taken back."""
    told = medusa.prices(on_sale)[0].get("cetech_sellers")
    if not told:
        return told
    names = {row["id"]: row["name"] for row in medusa.staff("sales-channels")["sales_channels"]}
    return {names[shop]: tuple((by.get("ghs") or {}).get(key) for key in ("company", "company_name", "sku")) for shop, by in told.items()}


def sold_on(product, surface, yes):
    """A PIM Manager takes a sales surface off a product's Not Sold On list and makes the product ready for the shops
    again, or puts the surface on the list. What stood in the way."""
    from cetech_pim.services import simple

    with as_the("manager"):
        model = frappe.get_doc("PIM Product Model", product)
        model.set("not_sold_on", [row for row in model.not_sold_on if row.sales_surface != surface])
        if not yes:
            model.append("not_sold_on", {"sales_surface": surface, "reason": "Its own company sells it"})
        model.save()
        problems = simple.make_ready_for_shops(product)["problems"] if yes else []
        keep()
    return problems


def products_note():
    return frappe.db.get_value("Bridge Store Connection", STORE, "last_products_note") or ""


TRANSFER = "Shop transfer (before VAT)"  # the price list of what a business charges the shop company (ADR-0011)


def sold_to_the_shop(code, quantity):
    """The Sales Invoice of the company that owns goods to the shop company that sold them: the goods leave the
    owner's warehouse, at the transfer price, as erpnext/companies/launch_stock.py writes it."""
    from erpnext.accounts.party import set_taxes
    from erpnext.controllers.accounts_controller import get_taxes_and_charges

    shop = frappe.db.get_value("Customer", {"is_internal_customer": 1, "represents_company": SHOP, "disabled": 0})
    template = set_taxes(shop, "Customer", today(), OWNER, frappe.db.get_value("Customer", shop, "customer_group"))
    price = frappe.db.get_value("Item Price", {"item_code": code, "price_list": TRANSFER}, "price_list_rate")
    warehouse = WAREHOUSES[OWNER][0]
    invoice = {
        "doctype": "Sales Invoice",
        "company": OWNER,
        "customer": shop,
        "selling_price_list": TRANSFER,
        "update_stock": 1,
        "set_warehouse": warehouse,
        "ignore_pricing_rule": 1,
        "taxes_and_charges": template,
        "taxes": get_taxes_and_charges("Sales Taxes and Charges Template", template) if template else [],
        "items": [{"item_code": code, "qty": quantity, "rate": price, "price_list_rate": price, "warehouse": warehouse}],
    }
    return submitted(frappe.get_doc(invoice))


def taken_in_by_the_shop(invoice):
    """The shop company's Purchase Invoice for that Sales Invoice (Create, Inter Company Purchase Invoice), which puts
    the goods in the shop company's own warehouse."""
    from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_inter_company_purchase_invoice

    bill = make_inter_company_purchase_invoice(invoice.name)
    bill.update({"update_stock": 1, "set_warehouse": WAREHOUSES[SHOP][0], "bill_no": invoice.name})
    for row in bill.items:
        row.warehouse = WAREHOUSES[SHOP][0]
    return submitted(bill)


def invoiced_to_the_shop(order):
    """The owning company submits its draft Sales Order and invoices it, and the goods leave its warehouse."""
    from erpnext.selling.doctype.sales_order.sales_order import make_sales_invoice

    own = frappe.get_doc("Sales Order", order)
    own.submit()
    invoice = make_sales_invoice(own.name)
    invoice.update({"update_stock": 1, "set_warehouse": WAREHOUSES[OWNER][0]})
    for row in invoice.items:
        row.warehouse = WAREHOUSES[OWNER][0]
    return submitted(invoice)


@contextmanager
def supplying_the_shop_per_order(company):
    """The box Supplies the shop per online order on a company's form, ticked for what follows and unticked after."""
    with as_the("system"):
        form = frappe.get_doc("Company", company)
        form.supplies_online_orders = 1
        form.save()
        keep()
    try:
        yield
    finally:
        frappe.db.rollback()
        frappe.set_user("Administrator")
        frappe.db.set_value("Company", company, "supplies_online_orders", 0)
        keep()


def torch_sellers(codes=None):
    """The torch's seller in each of the two shops, as Medusa should hold them; with each company's own SKU when given."""
    codes = codes or {}
    return {"Matlao shop": ("cetech", OWNER, codes.get(OWNER)), "CETECH Next.js shop": ("cb", SHOP, codes.get(SHOP))}


@journey
def two_companies_sell_one_product_each_under_its_own_sku():
    """CETECH Ghana's torch stands in the Matlao shop, where CETECH Ghana sells it itself. Consolidated Businesses is
    to sell the same torch in the CETECH web shop. A shop takes that only with Who Sells in Each Shop filled in; then
    Medusa is told who sells in which shop, each company under its own SKU, an order from each shop lands in its
    seller's books, and the goods are counted once. The second company's torch passes from the first company to it
    before it is handed over, by hand and then by the store app's own order to the first company. Taken back,
    everything is as it was."""
    from cetech_pim import api
    from cetech_pim.services import company_skus, details_done
    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    MATLAO, WEB = "Matlao shop", "CETECH Next.js shop"
    one_seller = {MATLAO: ("cb", SHOP, None), WEB: ("cb", SHOP, None)}  # of the drill, which one company sells in both shops
    product, version = frappe.db.get_value("PIM SKU", {"erp_item": TORCH}, ["product_model", "name"])
    on_sale, code = sku(TORCH), frappe.db.get_value("PIM Product Model", product, "product_model_code")
    shops = {line.sales_surface: line.medusa_sales_channel for line in frappe.get_doc("Bridge Store Connection", STORE).medusa_channels}
    rows = (
        (shops["medusa_cb"], OWNER, "medusa_cg", PRICES),
        (shops["medusa_cb"], SHOP, "medusa_cb", PRICES),
        (shops["medusa_cetech"], SHOP, "medusa_cetech", PRICES),
    )

    send_products()
    found = medusa.product(on_sale) or {}
    seen = (found.get("shops"), found.get("beside", {}).get("company_name"), bool(sellers_at_medusa(on_sale)), "two companies" in products_note())
    check(seen == ({MATLAO}, OWNER, False, False), "the torch is approved for the other company's web shop too, and on its Not Sold On list for it. That is one company: CETECH Ghana goes on selling it in the Matlao shop, and the round leaves nothing out", seen)

    problems = sold_on(product, "medusa_cetech", True)
    back_on_the_list = []
    try:
        send_products()
        seen = (problems, medusa.channels(on_sale), f"The product {code} is listed on sales surfaces of two companies" in products_note(), "Not Sold On list" in products_note())
        check(seen == ([], {MATLAO}, True, True), "a PIM Manager takes the web shop off the torch's Not Sold On list. One Medusa product sells for one company, so the round leaves the torch as it is, and says why and how to undo it", products_note()[-230:])

        told = refused_to("sales", lambda: who_sells(rows, several_sellers=1))
        check(bool(told), "a sales manager may not fill in who sells in each shop", told[:90])
        told = [refused_to("system", lambda: who_sells((), several_sellers=1)), refused_to("system", lambda: who_sells(rows[1:], several_sellers=1))]
        seen = (f"no line for {SHOP} selling what is listed on medusa_cb" in told[0], f"no line for {OWNER} selling what is listed on medusa_cg" in told[1])
        check(seen == (True, True), "a System Manager ticks Several Companies May Sell the Same Product with no lines, and then without CETECH Ghana's: both are refused, and each time the line that is missing is named", [words[:105] for words in told])

        with several_companies_may_sell(*rows):
            send_products()
            send_stock()
            on_offer = medusa.on_offer(on_sale)
            seen = (medusa.channels(on_sale), sellers_at_medusa(on_sale), "two companies" in products_note())
            check(seen == ({MATLAO, WEB}, torch_sellers(), False), "with the three lines the box is ticked. At the next round the torch stands in both shops, and Medusa is told that CETECH Ghana sells it in the Matlao shop and Consolidated Businesses in the CETECH web shop", seen[1])
            seen = (sellers_at_medusa(sku("J-DRILL")), sellers_at_medusa(sku("J-CEMENT")), medusa.channels(sku("J-DRILL")), medusa.channels(sku("J-CEMENT")))
            right = (one_seller, {MATLAO: ("cetech", OWNER, None)}, {MATLAO, WEB}, {MATLAO})
            check(seen == right, "the goods that one company sells stay in the shops they were in, each with its one seller named: the drill in both, the cement in the Matlao shop", seen[:2])

            with as_the("editor"):
                did = details_done.press(product)["did"]
                keep()
            told = refused_to("editor", lambda: company_skus.add_company(product, version, SHOP))
            with as_the("manager"):
                hers = company_skus.add_company(product, version, SHOP)["code"]
                keep()
            codes = api.company_skus(item_code=TORCH)
            seen = ("Only a PIM Manager" in told, sorted(codes) == sorted((OWNER, SHOP)), codes.get(SHOP) == hers, len({on_sale, TORCH, *codes.values()}))
            check(seen == (True, True, True, 4), "General details are done gives CETECH Ghana its own SKU for the torch. An Editor may not add another company that sells it; a PIM Manager adds Consolidated Businesses, which gets a code of its own: four codes, none like another", (told[:80], did))

            send_products()
            check(sellers_at_medusa(on_sale) == torch_sellers(), "Send Each Company's SKU is not ticked, so Medusa is told the sellers as before, without their codes", sellers_at_medusa(on_sale))
            with a_system_manager_sets(send_company_skus=1):
                send_products()
                seen = (sellers_at_medusa(on_sale), bool(medusa.variant(on_sale)), [medusa.variant(own) for own in codes.values()], sellers_at_medusa(sku("J-DRILL")))
                check(seen == (torch_sellers(codes), True, [None, None], one_seller), "a System Manager ticks it: each seller of the torch now carries its company's own SKU, the version at Medusa keeps the code it had, and the drill, whose company has no code of its own, is named as before", seen[0])

                orders = {MATLAO: medusa.order([(on_sale, 1)], delivery="Pick up"), WEB: medusa.order([(on_sale, 1)], delivery="Pick up", at="cetech")}
                read_orders()
                sales, seen = {}, {}
                for shop, order in orders.items():
                    kept = store_orders(order["id"])
                    sales[shop] = sale = frappe.get_doc("Sales Order", kept[0].sales_order) if len(kept) == 1 and kept[0].sales_order else None
                    books = sale and (sale.company, sale.items[0].warehouse, flt(sale.grand_total, 2))
                    seen[shop] = ([row.order_company for row in kept], books, " ".join(filter(None, (kept[0].payment_problem, kept[0].problem))) if kept else "")
                right = {MATLAO: ([OWNER], (OWNER, WAREHOUSES[OWNER][0], 50), ""), WEB: ([SHOP], (SHOP, WAREHOUSES[SHOP][0], 50), "")}
                check(seen == right, "a shopper buys one torch in each shop and pays. The Matlao order is a draft Sales Order in CETECH Ghana's books, from its warehouse; the web shop's is in Consolidated Businesses' books", seen)

                send_stock()
                seen = [medusa.on_offer(on_sale)]
                with as_the("owner_staff"):
                    sales[MATLAO].submit()
                    keep()
                send_stock()
                seen.append(medusa.on_offer(on_sale))
                check(seen == [on_offer - 2, on_offer - 2], "the goods are the same goods whoever sells them: two torches fewer are on offer after the two orders, and still two fewer after CETECH Ghana's staff submit theirs", (on_offer, seen))

                holds = {row["name"]: row["id"] for row in medusa.staff("stock-locations", fields="id,name")["stock_locations"]}
                had = shelf(TORCH, WAREHOUSES[OWNER][0])
                with as_the("owner_staff"):
                    note = submitted(make_delivery_note(sales[MATLAO].name))
                send()
                status, parcels = medusa.parcels(orders[MATLAO]["id"])
                seen = (note.company, shelf(TORCH, WAREHOUSES[OWNER][0]) - had, status in ("fulfilled", "shipped", "delivered"), [parcel["location_id"] == holds["Consolidated Businesses store"] for parcel in parcels])
                check(seen == (OWNER, -1, True, [True]), "CETECH Ghana's staff hand their torch over with a Delivery Note from their own warehouse. Medusa is told, at the stock location that shows the torch's stock", (status, seen))

                with as_the("sales"):
                    sales[WEB].submit()
                    keep()
                told = refused_to("sales", lambda: submitted(make_delivery_note(sales[WEB].name)))
                send_stock()
                said = [words for words in said_on("Sales Order", sales[WEB].name) if "own shelf" in words]
                seen = (WAREHOUSES[SHOP][0] in told, shelf(TORCH), medusa.on_offer(on_sale), [OWNER in words for words in said])
                check(seen == (True, 0, on_offer - 2, [True]), "Consolidated Businesses' staff submit their order, and the store app writes on it that CETECH Ghana's goods are to come from the shop company's own shelf. That shelf has none, so ERPNext refuses the hand-over and names the warehouse. No torch more or fewer is on offer", (told[:170], said))
                had = shelf(TORCH, WAREHOUSES[OWNER][0])
                told = refused_to("owner_staff", lambda: sold_to_the_shop(TORCH, 1))
                check(not told, "CETECH Ghana's staff sell that one torch to the shop company, with a Sales Invoice that takes it out of their stock", told[:170])
                invoice = frappe.get_last_doc("Sales Invoice", {"company": OWNER, "docstatus": 1})
                told = refused_to("accounts", lambda: taken_in_by_the_shop(invoice))
                bill = frappe.db.get_value("Purchase Invoice", {"inter_company_invoice_reference": invoice.name, "docstatus": 1}, ["company", "grand_total"])
                send_stock()
                seen = (told, flt(invoice.net_total, 2), bill and (bill[0], flt(bill[1], 2) == flt(invoice.grand_total, 2)), shelf(TORCH, WAREHOUSES[OWNER][0]) - had, shelf(TORCH), medusa.on_offer(on_sale))
                check(seen == ("", 40.42, (SHOP, True), -1, 1, on_offer - 2), "the shop company's accounts make the Purchase Invoice from it. The torch is in the shop company's warehouse, at the retail price before VAT less 3%, for the same total in both books, and the figure on offer has not moved", seen)
                with as_the("sales"):
                    note = submitted(make_delivery_note(sales[WEB].name))
                send()
                send_stock()
                status, parcels = medusa.parcels(orders[WEB]["id"])
                seen = (note.company, shelf(TORCH), status in ("fulfilled", "shipped", "delivered"), len(parcels), medusa.on_offer(on_sale))
                check(seen == (SHOP, 0, True, 1, on_offer - 2), "now Consolidated Businesses hands its torch over with its own Delivery Note, and Medusa is told. Two torches were sold, and two fewer are on offer", (status, seen))

                with supplying_the_shop_per_order(OWNER):
                    again = medusa.order([(on_sale, 1)], delivery="Pick up", at="cetech")
                    read_orders()
                    kept = store_orders(again["id"])
                    sale = frappe.get_doc("Sales Order", kept[0].sales_order)
                    with as_the("sales"):
                        sale.submit()
                        keep()
                    asked = sorted(set(frappe.get_all("Purchase Order Item", filters={"sales_order": sale.name}, pluck="parent")))
                    order = frappe.get_doc("Purchase Order", asked[0]) if len(asked) == 1 else frappe._dict()
                    theirs = frappe.db.get_value("Sales Order", {"inter_company_order_reference": order.name or "none"}, ["name", "company", "docstatus", "grand_total"], as_dict=True) or frappe._dict()
                    said = [words for words in said_on("Sales Order", sale.name) if "supplies this order" in words]
                    seen = ((order.company, order.docstatus, flt(order.net_total, 2)), (theirs.company, theirs.docstatus, theirs.grand_total == order.grand_total), [order.name in words and theirs.name in words for words in said])
                    check(seen == ((SHOP, 1, 40.42), (OWNER, 0, True), [True]), "the other way: Supplies the shop per online order is ticked on CETECH Ghana, and a shopper buys a third torch in the web shop. When Consolidated Businesses' staff submit that order, the store app orders the torch from CETECH Ghana: the shop company's Purchase Order at the same 40.42, and a draft Sales Order in CETECH Ghana's books for the same total. The order names both", (seen, said))
                    told = [refused_to("owner_staff", lambda: invoiced_to_the_shop(theirs.name))]
                    invoice = frappe.get_last_doc("Sales Invoice", {"company": OWNER, "docstatus": 1})
                    told.append(refused_to("accounts", lambda: taken_in_by_the_shop(invoice)))
                    bill = frappe.get_last_doc("Purchase Invoice", {"company": SHOP, "docstatus": 1})
                    order.reload()
                    seen = (told, [row.sales_order for row in invoice.items] == [theirs.name], bill.inter_company_invoice_reference == invoice.name, [row.purchase_order for row in bill.items] == [order.name], (order.status, order.per_received, order.per_billed), shelf(TORCH))
                    check(seen == (["", ""], True, True, True, ("Completed", 100, 100), 1), "CETECH Ghana's staff submit their Sales Order and invoice it, which takes the torch out of their stock, and the shop company's accounts make the Purchase Invoice from that invoice. It finds the Purchase Order by itself, which is complete with it, and the torch is in the shop company's warehouse", seen)
                    told = refused_to("sales", lambda: submitted(make_delivery_note(sale.name)))
                    send()
                    send_stock()
                    seen = (told, shelf(TORCH), medusa.parcels(again["id"])[0] in ("fulfilled", "shipped", "delivered"), medusa.on_offer(on_sale))
                    check(seen == ("", 0, True, on_offer - 3), "Consolidated Businesses hands this torch over as well, and Medusa is told. Three torches were sold, and three fewer are on offer", seen)
                seen = frappe.db.get_value("Company", OWNER, "supplies_online_orders")
                check(seen == 0, "the box on CETECH Ghana is unticked again, as on every company today", seen)

            problems = sold_on(product, "medusa_cetech", False)
            back_on_the_list.append(True)
            send_products()
            seen = (problems, medusa.channels(on_sale), sellers_at_medusa(on_sale))
            check(seen == ([], {MATLAO}, {MATLAO: ("cetech", OWNER, None)}), "the PIM Manager puts the web shop back on the torch's Not Sold On list: it leaves that shop at the next round, and CETECH Ghana is its one seller", seen)
    finally:
        if not back_on_the_list:
            frappe.db.rollback()
            frappe.set_user("Administrator")
            sold_on(product, "medusa_cetech", False)

    send_products()
    read_orders()
    found = medusa.product(on_sale) or {}
    connection = frappe.get_doc("Bridge Store Connection", STORE)
    seen = (connection.several_sellers, len(connection.medusa_sellers), found.get("shops"), found.get("beside", {}).get("company_name"), sellers_at_medusa(on_sale), sellers_at_medusa(sku("J-DRILL")), medusa.channels(sku("J-DRILL")), "two companies" in products_note())
    check(seen == (0, 0, {MATLAO}, OWNER, {}, {}, {MATLAO, WEB}, False), "the box is unticked and the lines are gone: the next round takes every list of sellers back, and each product is in the shops it was in before, sold by its one company", seen)
    still = store_orders(orders[WEB]["id"])
    seen = ([row.order_company for row in still], [row.sales_order for row in still] == [sales[WEB].name], frappe.db.get_value("Sales Order", sales[WEB].name, ["docstatus", "company"]))
    check(seen == ([SHOP], True, (1, SHOP)), "the order that Consolidated Businesses took in the web shop stays in its books, whatever is changed afterwards", seen)


@journey
def companies_kept_apart():
    """A person who works for one company sees nothing of another's. Run after the others: it needs their records."""
    from frappe.desk.query_report import run

    records = ("Sales Order", "Delivery Note", "Sales Invoice", "Payment Entry", "GL Entry")
    others = {doctype: frappe.db.get_value(doctype, {"company": SHOP}) for doctype in records}
    missing = [doctype for doctype, name in others.items() if not name]
    if not check(not missing, "the shop has records to hide", missing or ""):
        return
    frappe.set_user(login("owner_staff"))
    for doctype, name in others.items():
        seen = {row.company for row in frappe.get_list(doctype, fields=["company"], limit=0)}
        check(seen <= {OWNER} and not frappe.has_permission(doctype, "read", name), f"{doctype}: only their own company's", seen or "none")
    told = refused(lambda: frappe.get_list("Bridge Store Order", limit=1))
    check(told or not frappe.get_list("Bridge Store Order", filters={"order_company": SHOP}, limit=1), "store orders: only their own company's")
    period = {"company": SHOP, "from_date": today(), "to_date": today()}
    for report, filters in {
        "General Ledger": {**period, "group_by": "Group by Voucher (Consolidated)"},
        "Accounts Receivable": {"company": SHOP, "report_date": today(), "range": "30, 60, 90, 120"},
        "Stock Balance": period,
        "Sales Register": period,
    }.items():
        shown = []
        told = refused(lambda report=report, filters=filters, shown=shown: shown.extend(run(report, filters=filters, ignore_prepared_report=True)["result"]))
        leaked = [row for row in shown if isinstance(row, dict) and (row.get("voucher_no") or row.get("item_code") or row.get("customer"))]
        check(not leaked, f"report {report} on the other company: refused or empty", told[:80])


@journey
def the_store_does_not_answer():
    from cetech_commerce_bridge.medusa import stock
    from cetech_commerce_bridge.sending import CHANGE

    code = sku("J-FAN")
    send_stock()
    before = medusa.on_offer(code)
    line = {"item_code": "J-FAN", "qty": 3, "s_warehouse": "Stores - CB"}
    submitted(frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Issue", "company": SHOP, "items": [line]}))
    stock.queue_stock(STORE)
    keep()
    store_line("down")
    send()
    store_line("ok")
    check(frappe.db.exists(CHANGE, {"status": "Will Retry"}) and medusa.on_offer(code) == before, "store down: the new figure waits")
    frappe.db.set_value(CHANGE, {"status": "Will Retry"}, "next_attempt_after", None)
    keep()
    send()
    check(medusa.on_offer(code) == before - 3, "store back: the figure arrives", (before, medusa.on_offer(code)))

    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    order = bought(GLOVE=1)
    sale = draft(order["id"])
    sale.submit()
    submitted(make_delivery_note(sale.name))
    store_line("lose")
    send(1)
    store_line("ok")
    change = frappe.get_last_doc(CHANGE, {"operation": ("like", "%fulfil%")})
    check(change.status == "Not Confirmed", "told that it was sent, answer lost: not said again on a guess", change.status)
    send()
    seen = medusa.staff(f"orders/{order['id']}", fields="id,*fulfillments")["order"]["fulfillments"]
    check(len(seen) == 1, "Medusa has one parcel, not two", len(seen))


def main(site, names):
    unknown = set(names) - set(JOURNEYS)
    if unknown:
        sys.exit(f"No such journey: {', '.join(sorted(unknown))}. There are: {', '.join(JOURNEYS)}")
    SITE.append(site)
    frappe.init(site=site)
    frappe.connect()
    if not frappe.conf.allow_tests:
        sys.exit("Refused: this site does not have allow_tests, so it may be somebody's.")
    frappe.flags.mute_emails = True
    cssutils.log.setLevel(logging.CRITICAL)  # or every email ERPNext writes fills the page with remarks on its styles
    frappe.set_user("Administrator")
    store_line("ok")
    shelves_are_filled()
    for name in names or JOURNEYS:
        print(f"\n{name.replace('_', ' ').capitalize()}", flush=True)
        store_line("ok")
        frappe.set_user("Administrator")
        try:
            JOURNEYS[name]()
        except Exception as e:
            traceback.print_exc(limit=-3)
            check(False, f"stopped: {str(e)[:300]}")
            frappe.db.rollback()
    store_line("ok")
    wrong = [what for right, what in results if not right]
    print(f"\n{len(results) - len(wrong)} of {len(results)} checks as they should be")
    for what in wrong:
        print("  not:", what)
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
