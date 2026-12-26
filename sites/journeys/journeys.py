"""Whole pieces of business, from the shopper or the cashier to the books, on the practice site of start.sh.

From the bench's `sites` folder:

    ../env/bin/python journeys.py <site> [name of a journey ...]

Each journey says what it saw, line by line, and the run ends with 1 when a line is not as it should be. Where
the app offers staff a button, the function behind it is called. The timed work is called here too, because
the practice bench has no scheduler. Refused: a site without `allow_tests`.
"""

import json
import subprocess
import sys
import time
import traceback
import uuid
from concurrent.futures import ThreadPoolExecutor

import frappe
import medusa
import requests
from frappe.utils import add_days, flt, today
from prepare import GOODS, OWNER, PLANS, PRICES, SHOP, STORE, login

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


def receive(code, quantity, cost):
    line = {"item_code": code, "qty": quantity, "t_warehouse": "Stores - CB", "basic_rate": cost}
    submitted(frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Receipt", "company": SHOP, "items": [line]}))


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
    sale.submit()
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
    sale.submit()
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
    both = till_sale({"J-GLOVE": 1, "J-BULB": 1}, {"Cash": 20, "Mobile Money": 17})
    check(both.status == "Paid" and flt(both.grand_total) == 37, "one sale paid in two ways")
    channels = set(frappe.get_all("GL Entry", filters={"voucher_no": cash.name}, pluck="sales_channel"))
    check(channels == {"Shop till"}, "every line in the books says Shop till", channels)
    frappe.set_user(login("cashier"))
    back = make_return_doc("Sales Invoice", cash.name)
    back.items[0].qty = back.items[0].stock_qty = -1
    back.set("payments", [{"mode_of_payment": "Cash", "amount": -25}])
    submitted(back)
    check(flt(back.grand_total) == -25 and shelf("J-BULB") == before - 2, "one bulb brought back: cash returned, on the shelf again")
    drawer = close_shift()
    check(drawer == 100 + 50 + 20 - 25, "the shift closes, and the cash is what is in the drawer", drawer)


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


def till_sale(goods, paid):
    frappe.set_user(login("cashier"))
    profile = frappe.get_cached_doc("POS Profile", till())
    sale = frappe.new_doc("Sales Invoice")
    sale.update({"is_pos": 1, "is_created_using_pos": 1, "pos_profile": profile.name, "company": SHOP})
    sale.update({"customer": "Walk in", "set_warehouse": profile.warehouse, "update_stock": 1})
    for code, quantity in goods.items():
        sale.append("items", {"item_code": code, "qty": quantity, "warehouse": profile.warehouse})
    sale.set_missing_values()
    sale.set("payments", [{"mode_of_payment": way, "amount": amount} for way, amount in paid.items()])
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
