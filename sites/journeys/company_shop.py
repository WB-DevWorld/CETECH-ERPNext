"""A company's own shop on the Medusa server that other shops use, walked from a sample product to the books.

For the practice system of start.sh, after the company and its shop are made there and at its Medusa (README.md,
"A company's own shop"). From the bench's `sites` folder:

    ../env/bin/python company_shop.py <site> --company <Company> --channel sc_... --key pk_... [--code J-SAMPLE]

It makes one sample product of the company with stock and a price, sends it, buys one in the company's shop with
Paystack, and follows the order into the company's own books and back to Medusa. Every check also asks that the
other shops see nothing of it. Each line says what it saw, and the run ends with 1 when one is not as it should be.
Refused: a site without `allow_tests`.
"""

import argparse
import logging
import sys

import cssutils
import frappe
import journeys
import medusa
import prepare
from frappe.utils import flt
from journeys import check, draft, keep, read_orders, send, send_products, send_stock, shelf, store_orders, submitted

COST, PRICE, PIECES = 100, 180, 20


def sample(code, company, surface, price_list):
    """One product of the company, through the PIM, for its own shop alone."""
    abbr = frappe.db.get_value("Company", company, "abbr")
    prepare.WAREHOUSES[company] = (f"Stores - {abbr}", f"Main - {abbr}")
    if frappe.db.exists("Item", code):
        return  # made by an earlier walk
    was, prepare.PRICES = prepare.PRICES, price_list
    try:
        number = 900 + frappe.db.count("Item")
        prepare.stocked_product(number, code, company, PRICE, COST, PIECES, (surface,), ())
    finally:
        prepare.PRICES = was
    from cetech_pim.services import details_done

    with journeys.as_the("editor"):  # General details are done: the company gets its own SKU for it
        details_done.press(frappe.db.get_value("PIM SKU", {"erp_item": code}, "product_model"))
        keep()


def every_shop_sells():
    """Who Sells in Each Shop for the shops of start.sh, beside the line the company's shop has already. Staging and
    production have both boxes ticked, so the walk is made that way too."""
    connection = frappe.get_doc("Bridge Store Connection", journeys.STORE)
    shops = {line.sales_surface: line.medusa_sales_channel for line in connection.medusa_channels}
    there = {(line.sales_surface, line.company) for line in connection.medusa_sellers}
    for surface, channel, company in (
        ("medusa_cg", shops["medusa_cb"], prepare.OWNER),
        ("medusa_cb", shops["medusa_cb"], prepare.SHOP),
        ("medusa_cetech", shops["medusa_cetech"], prepare.SHOP),
    ):
        if (surface, company) not in there:
            row = {"medusa_sales_channel": channel, "sales_surface": surface, "company": company}
            connection.append("medusa_sellers", {**row, "price_list": prepare.PRICES})
    connection.update({"several_sellers": 1, "send_company_skus": 1})
    connection.save()
    keep()


def walk(args):
    from cetech_pim import api

    company = args.company
    connection = frappe.get_doc("Bridge Store Connection", journeys.STORE)
    line = next(row for row in connection.medusa_sellers if row.medusa_sales_channel == args.channel)
    shop_name = next(row["name"] for row in medusa.staff("sales-channels")["sales_channels"] if row["id"] == args.channel)
    tag = next(row.sales_channel for row in connection.medusa_channels if row.medusa_sales_channel == args.channel)
    warehouse = f"Stores - {frappe.db.get_value('Company', company, 'abbr')}"
    drill = journeys.sku("J-DRILL")

    send_products()
    send_stock()
    before = (medusa.channels(drill), medusa.prices(drill)[1], medusa.on_offer(drill))
    sample(args.code, company, line.sales_surface, line.price_list)
    every_shop_sells()
    send_products()
    send_stock()
    code = journeys.sku(args.code)
    offered = medusa.on_offer(code)  # a little under the shelf: the connection keeps some back
    seen = (medusa.channels(code), medusa.prices(code)[1], 0 < offered <= shelf(args.code, warehouse))
    check(seen == ({shop_name}, [(PRICE, None, None)], True), f"the sample is in {company}'s shop alone, at the price of its own list and with its own stock", seen)
    told = journeys.sellers_at_medusa(code) or {}
    own = api.company_skus(item_code=args.code).get(company)
    right = own and {shop: by[1:] for shop, by in told.items()} == {shop_name: (company, own)}
    check(right, f"Medusa is told that {company} sells it there under its own SKU, and nobody else anywhere", told)
    seen = (medusa.channels(drill), medusa.prices(drill)[1], medusa.on_offer(drill))
    check(seen == before, "another company's product stands in the shops it stood in, at its price and with its stock", seen)
    listed = {row["id"] for row in medusa.shop("products", params={"limit": 100, "fields": "id"}, at="matlao")["products"]}
    own = {row["id"] for row in medusa.shop("products", params={"limit": 100, "fields": "id"}, at="new")["products"]}
    product = medusa.variant(code)["product_id"]
    check(product in own and not own & listed, f"a visitor of {company}'s shop sees its goods only, and a visitor of another shop does not see them", (len(own), len(listed)))

    choices = medusa.basket([(code, 1)], delivery="Next-day", at="new", seller=company)
    fee = flt(choices["shipping_total"], 2)
    _cart, asked, orders = medusa.paid_by_paystack([(code, 1)], delivery="Next-day", at="new", seller=company)
    check(len(orders) == 1, "a shopper pays in cedis with Paystack and has one order", (asked.get("amount"), asked.get("currency"), len(orders)))
    order_id = orders[0]["id"]
    read_orders()
    kept = store_orders(order_id)
    seen = [(row.order_company, row.intake_state, row.problem or "", row.payment_problem or "") for row in kept]
    check(len(kept) == 1 and kept[0].sales_order, "the order is taken over, with nothing for a person to put right", seen)
    sale = draft(order_id)
    seen = (sale.company, sale.currency, sale.items[0].warehouse, sale.items[0].cost_center, flt(sale.grand_total, 2), sale.get("sales_channel"))
    right = (company, "GHS", warehouse, f"Main - {warehouse.split(' - ')[1]}", flt(PRICE + fee, 2), tag)
    check(seen == right, f"its draft Sales Order is in {company}'s own books, for what the shopper paid, and says which shop", seen)
    books = {frappe.db.get_value("Account", row.account_head, "company") for row in sale.taxes}
    check(books == {company} and sale.taxes, "its tax and its delivery charge stand on accounts of that company", [(row.account_head, flt(row.tax_amount, 2)) for row in sale.taxes])

    sale.submit()
    keep()
    payments = frappe.get_all("Payment Entry Reference", filters={"reference_name": sale.name}, pluck="parent")
    paid = [frappe.db.get_value("Payment Entry", name, ["company", "paid_to", "paid_amount"]) for name in payments]
    clearing = f"Paystack Clearing - {warehouse.split(' - ')[1]}"
    check(paid == [(company, clearing, flt(PRICE + fee, 2))], "submitted, it has one draft payment, into that company's own Paystack account", paid)
    for name in payments:
        submitted(frappe.get_doc("Payment Entry", name))

    from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note

    had = shelf(args.code, warehouse)
    submitted(make_delivery_note(sale.name))
    send()
    send_stock()
    status, parcels = medusa.parcels(order_id)
    seen = (shelf(args.code, warehouse) - had, status in ("fulfilled", "shipped", "delivered"), len(parcels), medusa.on_offer(code) < offered)
    check(seen == (-1, True, 1, True), "handed over, one piece fewer is on the shelf, fewer are on offer, and Medusa is told once", (status, seen))

    # Mobile Money, sent by hand, where the connection has an account of the company for it (shop_payments.py)
    lines = frappe.get_all("Bridge Payment Account", filters={"parent": journeys.STORE}, fields=["payment_method", "account"])
    mobile = [row.account for row in lines if row.payment_method == "Momo" and frappe.db.get_value("Account", row.account, "company") == company]
    if not mobile:
        return print("  --    no Mobile Money account of the company on the connection: not walked")
    order = medusa.order([(code, 1)], "pp_momo_momo", delivery="Next-day", at="new", seller=company)
    proof = medusa.send_mobile_money_proof(order["id"], at="new")
    read_orders()
    check(not store_orders(order["id"])[0].sales_order, "Mobile Money that nobody has confirmed makes no Sales Order")
    medusa.staff(f"momo/{proof['id']}/confirm", "POST", {})
    read_orders()
    sale = draft(order["id"])
    sale.submit()
    keep()
    entry = frappe.get_doc("Payment Entry", store_orders(order["id"])[0].payment_entry)
    seen = (sale.company, entry.company, entry.paid_to, flt(entry.paid_amount, 2) == flt(sale.grand_total, 2))
    check(seen == (company, company, mobile[0], True), "confirmed by staff, the order and its draft payment are in the company's books, in its own Mobile Money account", seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site")
    parser.add_argument("--company", required=True)
    parser.add_argument("--channel", required=True)
    parser.add_argument("--key", required=True, help="the publishable key that new-shop printed")
    parser.add_argument("--code", default="J-SAMPLE")
    args = parser.parse_args()
    frappe.init(site=args.site)
    frappe.connect()
    if not frappe.conf.allow_tests:
        sys.exit("Refused: this site does not have allow_tests, so it may be somebody's.")
    frappe.flags.mute_emails = True
    cssutils.log.setLevel(logging.CRITICAL)
    frappe.set_user("Administrator")
    journeys.store_line("ok")
    medusa.KEYS["new"] = args.key
    walk(args)
    wrong = [what for right, what in journeys.results if not right]
    print(f"\n{len(journeys.results) - len(wrong)} of {len(journeys.results)} checks as they should be")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
