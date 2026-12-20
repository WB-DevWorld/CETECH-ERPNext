"""Weekly settlement between the shop and each business that supplies it (ADR-0011; Frank, 20 Dec 2026).

The shop (Consolidated Businesses) buys each business's goods by ERPNext's inter-company invoices
(the business's Sales Invoice to the shop, the shop's Inter Company Purchase Invoice from it) and
sends unsold goods back by returns (credit note in the business, debit note in the shop). Once a
week this script, for each business with a balance with the shop up to the day given:

1. prints its **statement**: what it invoiced the shop in the week, what came back, what the shop
   sold of its goods (Shop Sales of Our Goods), and what the shop owes it up to that day, invoice by
   invoice, returns netted;
2. with --apply, makes **two draft Payment Entries** for that balance: in the shop, paying the
   business's internal Supplier, from the shop's bank account (else its cash account), allocated to
   each open Purchase Invoice and debit note; and in the business, receiving the same amount from
   its internal Customer (the shop), allocated to its open Sales Invoices and credit notes.

Nothing is submitted: a person checks both drafts against the statement, pays, and submits them
(the same day and amount, the bank reference on both). An invoice already on a draft or submitted
Payment Entry is not put on another. A business that the shop owes nothing gets no draft; one whose
balance is below zero (more returned than invoiced) is listed and gets none: the credit stays open
and nets against its next invoices. When the two companies' books differ (an invoice or return on
one side only), the business is listed and gets no draft until they match.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/settlement.py <site>                       # statement up to today
        ../env/bin/python /path/to/settlement.py <site> --to 2027-01-10       # up to that day (week = 7 days to it)
        ../env/bin/python /path/to/settlement.py <site> --to 2027-01-10 --apply

Options: --shop "<company>" (default Consolidated Businesses); --to <day>; --business "<company>"
(only that one); --pay-from "<account>" (the shop's account to pay from); --receive-in
"<account>" for one business. Exit codes: 0 finished; 1 refused or failed, nothing written; 2
finished with businesses listed for a person.
"""

import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

SHOP = "Consolidated Businesses"
CENT = Decimal("0.01")


def say(text):
    print(text, flush=True)


def money(value):
    return Decimal(str(value or 0)).quantize(CENT, rounding=ROUND_HALF_UP)


def to_pay(open_invoices, already_on_a_payment):
    """The invoices to put on this week's payment: open ones (outstanding not 0) not already on a payment.

    open_invoices: [(name, outstanding)]; returns ([(name, outstanding)], total)."""
    rows = [(name, money(left)) for name, left in open_invoices if money(left) != 0 and name not in already_on_a_payment]
    return rows, sum((left for _, left in rows), Decimal(0))


def parse(argv):
    values = {"shop": SHOP, "to": None, "business": None, "pay_from": None, "receive_in": None, "apply": False}
    args = []
    it = iter(argv)
    names = {"--shop": "shop", "--to": "to", "--business": "business", "--pay-from": "pay_from", "--receive-in": "receive_in"}
    for arg in it:
        if arg == "--apply":
            values["apply"] = True
        elif arg in names:
            try:
                values[names[arg]] = next(it)
            except StopIteration as error:
                raise SystemExit(f"{arg} needs a value") from error
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    if len(args) != 1:
        raise SystemExit("usage: settlement.py <site> [--to YYYY-MM-DD] [--business X] [--shop X] [--pay-from A] [--receive-in A] [--apply]")
    if values["receive_in"] and not values["business"]:
        raise SystemExit("--receive-in is for one business: give --business too")
    if values["to"]:
        try:
            values["to"] = date.fromisoformat(values["to"])
        except ValueError as error:
            raise SystemExit("--to takes a day like 2027-01-10") from error
    return args[0], values


# ---------------------------------------------------------------- on the site


def internal_party(frappe, doctype, represents, allowed):
    flag = "is_internal_supplier" if doctype == "Supplier" else "is_internal_customer"
    for name in frappe.get_all(doctype, filters={flag: 1, "represents_company": represents, "disabled": 0}, pluck="name"):
        if frappe.db.exists("Allowed To Transact With", {"parenttype": doctype, "parent": name, "company": allowed}):
            return name
    return None


def open_invoices(frappe, doctype, company, party_field, party, to):
    return [
        (row.name, row.outstanding_amount)
        for row in frappe.get_all(
            doctype,
            filters={"company": company, party_field: party, "docstatus": 1, "posting_date": ["<=", to], "outstanding_amount": ["!=", 0]},
            fields=["name", "outstanding_amount"],
            order_by="posting_date, name",
        )
    ]


def on_payments(frappe, doctype, names):
    if not names:
        return set()
    return set(
        frappe.get_all(
            "Payment Entry Reference",
            filters={"reference_doctype": doctype, "reference_name": ["in", names], "docstatus": ["<", 2]},
            pluck="reference_name",
        )
    )


def week_totals(frappe, business, customer, start, to):
    rows = frappe.get_all(
        "Sales Invoice",
        filters={"company": business, "customer": customer, "docstatus": 1, "posting_date": ["between", [start, to]]},
        fields=["is_return", "net_total", "grand_total"],
    )
    supplied = [r for r in rows if not r.is_return]
    returned = [r for r in rows if r.is_return]
    return (
        sum((money(r.net_total) for r in supplied), Decimal(0)),
        sum((money(r.grand_total) for r in supplied), Decimal(0)),
        sum((money(r.grand_total) for r in returned), Decimal(0)),
    )


def shop_sold(frappe, business, shop, start, to):
    if not frappe.get_meta("Item").has_field("owning_company"):
        return None
    found = frappe.db.sql(
        """select coalesce(sum(line.net_amount), 0) from `tabSales Invoice Item` line
        join `tabSales Invoice` inv on inv.name = line.parent
        join `tabItem` item on item.name = line.item_code
        where inv.docstatus = 1 and inv.company = %s and item.owning_company = %s
            and inv.posting_date between %s and %s""",
        (shop, business, start, to),
    )
    return money(found[0][0] if found else 0)


def account_of(frappe, company, given=None):
    if given:
        return given if frappe.db.get_value("Account", {"name": given, "company": company, "is_group": 0}) else None
    for field in ("default_bank_account", "default_cash_account"):
        account = frappe.get_cached_value("Company", company, field)
        if account:
            return account
    return None


def draft_payment(frappe, kind, company, party_type, party, account, rows, total, to, label):
    from erpnext.accounts.party import get_party_account

    party_account = get_party_account(party_type, party, company)
    doctype = "Purchase Invoice" if party_type == "Supplier" else "Sales Invoice"
    entry = frappe.get_doc(
        {
            "doctype": "Payment Entry",
            "payment_type": kind,
            "company": company,
            "posting_date": to,
            "party_type": party_type,
            "party": party,
            "paid_from": account if kind == "Pay" else party_account,
            "paid_to": party_account if kind == "Pay" else account,
            "paid_amount": float(total),
            "received_amount": float(total),
            "source_exchange_rate": 1,
            "target_exchange_rate": 1,
            "reference_no": label[:140],
            "reference_date": to,
            "remarks": label,
            "references": [
                {"reference_doctype": doctype, "reference_name": name, "allocated_amount": float(left)}
                for name, left in rows
            ],
        }
    )
    entry.flags.ignore_permissions = True
    entry.insert()
    return entry.name


def main(argv):
    site, o = parse(argv)
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    listed = 0
    try:
        shop = o["shop"]
        if not frappe.db.exists("Company", shop):
            say(f"FAILED: no company {shop}; nothing written")
            return 1
        to = o["to"] or date.today()
        start = to - timedelta(days=6)
        pay_from = account_of(frappe, shop, o["pay_from"])
        if o["apply"] and not pay_from:
            say(f"FAILED: no account of {shop} to pay from (give --pay-from, or set the company's default bank or cash account); nothing written")
            return 1
        say(f"site {site}: {'APPLY (drafts only)' if o['apply'] else 'STATEMENT (reading only)'}; shop {shop}; week {start} to {to}; paying from {pay_from or '-'}")
        businesses = [o["business"]] if o["business"] else sorted(
            c for c in frappe.get_all("Company", pluck="name") if c != shop
        )
        for business in businesses:
            supplier = internal_party(frappe, "Supplier", business, shop)
            customer = internal_party(frappe, "Customer", shop, business)
            if not supplier or not customer:
                continue
            net, gross, back = week_totals(frappe, business, customer, start, to)
            sold = shop_sold(frappe, business, shop, start, to)
            theirs = open_invoices(frappe, "Sales Invoice", business, "customer", customer, to)
            ours = open_invoices(frappe, "Purchase Invoice", shop, "supplier", supplier, to)
            say("")
            if not (gross or back or sold or theirs or ours):
                say(f"== {business}: nothing this week, nothing owed")
                continue
            say(f"== {business} (supplier {supplier} in the shop; customer {customer} in {business})")
            say(f"   this week: invoiced to the shop {gross} ({net} before VAT); returned {back}")
            if sold is not None:
                say(f"   this week: the shop sold its goods for {sold} before VAT (report Shop Sales of Our Goods)")
            paying = on_payments(frappe, "Purchase Invoice", [n for n, _ in ours])
            rows_ours, total_ours = to_pay(ours, paying)
            rows_theirs, total_theirs = to_pay(theirs, on_payments(frappe, "Sales Invoice", [n for n, _ in theirs]))
            if paying:
                say(f"   already on a Payment Entry (draft or submitted), left out: {', '.join(sorted(paying))}")
            for name, left in rows_ours:
                say(f"   shop owes on {name}: {left}")
            say(f"   still to put on a payment, up to {to}: {total_ours} (in {business}'s books: {total_theirs})")
            if total_ours != total_theirs:
                listed += 1
                say(f"   LISTED: the two books differ by {total_ours - total_theirs}: an invoice of one side has no counterpart in the other; no drafts")
                continue
            if total_ours <= 0:
                if rows_ours:
                    listed += 1
                    say(f"   LISTED: more came back than is owed: {business} owes the shop {-total_ours}. No drafts; it stays open and nets against the next invoices (or {business} refunds it by hand)")
                else:
                    say("   nothing to pay")
                continue
            receive_in = account_of(frappe, business, o["receive_in"])
            if not receive_in:
                listed += 1
                say(f"   LISTED: no account of {business} to receive in (set its default bank or cash account); no drafts")
                continue
            label = f"Weekly settlement {start} to {to}, {business} and {shop}"
            if o["apply"]:
                pay = draft_payment(frappe, "Pay", shop, "Supplier", supplier, pay_from, rows_ours, total_ours, to, label)
                got = draft_payment(frappe, "Receive", business, "Customer", customer, receive_in, rows_theirs, total_theirs, to, label)
                say(f"   draft Payment Entries made: {pay} (shop pays) and {got} ({business} receives), {total_ours} each; check and submit both")
            else:
                say(f"   would make two draft Payment Entries of {total_ours}: shop pays from {pay_from or '-'}, {business} receives in {receive_in}")
        if o["apply"]:
            frappe.db.commit()
        else:
            frappe.db.rollback()
        say("")
        say("Nothing was submitted." if o["apply"] else "Nothing was written.")
        return 2 if listed else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
