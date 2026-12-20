"""Unsold goods back from the shop to the business that supplied them (ADR-0011; Frank, 20 Dec 2026).

The shop buys "with return rights": what it does not sell goes back. Both companies must book the
same return. ERPNext makes an Inter Company Purchase Invoice only from a sale, not from a return,
so each side's return is made from its own invoice. Given the business's Sales Invoice to the shop,
this script makes, as drafts, for the items and quantities named:

- in the business: the **credit note** (Sales Invoice return) against that invoice;
- in the shop: the **debit note** (Purchase Invoice return) against the shop's Inter Company Purchase
  Invoice made from it, with the credit note's number as the supplier's invoice number.

Same quantities, prices and taxes as the original, so the two match to the cent and the weekly
settlement (settlement.py) nets them. When the original moved stock, the returns move it back: out
of the shop's warehouse, into the business's. Nothing is submitted: a person checks that the goods
really went back, then submits the debit note and the credit note.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/returns.py <site> --invoice ACC-SINV-2027-00012 --return "PIM-000123=2,PIM-000124=1"
        ... --apply

Exit codes: 0 finished; 1 refused or failed, nothing written.
"""

import sys


def say(text):
    print(text, flush=True)


def parse_lines(text):
    """'PIM-1=2,PIM-2=1' -> {'PIM-1': 2.0, 'PIM-2': 1.0}; quantities above zero only."""
    wanted = {}
    for part in (text or "").split(","):
        if not part.strip():
            continue
        code, _, qty = part.partition("=")
        try:
            number = float(qty)
        except ValueError as error:
            raise SystemExit(f"--return takes ITEM=QUANTITY pairs; not {part.strip()!r}") from error
        if not code.strip() or number <= 0:
            raise SystemExit(f"--return takes ITEM=QUANTITY pairs with a quantity above 0; not {part.strip()!r}")
        wanted[code.strip()] = wanted.get(code.strip(), 0) + number
    if not wanted:
        raise SystemExit("--return names no item")
    return wanted


def trim(lines, wanted):
    """lines: [(row id, item, qty sold)]. Returns ({row id: -qty to return}, [problems])."""
    left = dict(wanted)
    keep, problems = {}, []
    for row, item, sold in lines:
        if left.get(item, 0) <= 0:
            continue
        take = min(left[item], sold)
        keep[row] = -take
        left[item] -= take
    for item, qty in sorted(left.items()):
        if qty > 0:
            problems.append(f"{item}: {qty:g} more than is left on the invoice")
    return keep, problems


def parse(argv):
    site, invoice, lines, apply = None, None, None, False
    it = iter(argv)
    for arg in it:
        try:
            if arg == "--apply":
                apply = True
            elif arg == "--invoice":
                invoice = next(it)
            elif arg == "--return":
                lines = parse_lines(next(it))
            elif arg.startswith("--"):
                raise SystemExit(f"unknown option {arg}")
            elif site is None:
                site = arg
            else:
                raise SystemExit("one site only")
        except StopIteration as error:
            raise SystemExit(f"{arg} needs a value") from error
    if not site or not invoice or not lines:
        raise SystemExit('usage: returns.py <site> --invoice <business Sales Invoice> --return "ITEM=QTY,..." [--apply]')
    return site, invoice, lines, apply


def make_return(frappe, doctype, name, keep_by_item, bill_no=None):
    from erpnext.controllers.sales_and_purchase_return import make_return_doc

    doc = make_return_doc(doctype, name)
    rows = []
    for row in doc.items:
        qty = keep_by_item.get(row.item_code, 0)
        if qty < 0:
            take = max(qty, row.qty)  # both negative: never more than this row sold
            row.qty = take
            if row.get("stock_qty") is not None:
                row.stock_qty = take * (row.conversion_factor or 1)
            keep_by_item[row.item_code] = qty - take
            rows.append(row)
    doc.items = rows
    if bill_no and doc.meta.has_field("bill_no"):
        doc.bill_no = bill_no
    doc.flags.ignore_permissions = True
    doc.insert()
    return doc


def main(argv):
    site, invoice, wanted, apply = parse(argv)
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    try:
        si = frappe.get_doc("Sales Invoice", invoice)
        if si.docstatus != 1 or si.is_return or not si.get("is_internal_customer") and not frappe.db.get_value("Customer", si.customer, "is_internal_customer"):
            say(f"FAILED: {invoice} is not a submitted sale from a business to the shop; nothing written")
            return 1
        pi = si.get("inter_company_invoice_reference")
        if not pi or frappe.db.get_value("Purchase Invoice", pi, "docstatus") != 1:
            say(f"FAILED: the shop has no submitted Purchase Invoice made from {invoice}; make it first (Create, Inter Company Purchase Invoice); nothing written")
            return 1
        returned = {}
        for row in frappe.get_all(
            "Sales Invoice Item",
            filters={"parenttype": "Sales Invoice", "docstatus": 1, "parent": ["in", frappe.get_all("Sales Invoice", filters={"return_against": invoice, "docstatus": 1}, pluck="name") or [""]]},
            fields=["item_code", "qty"],
        ):
            returned[row.item_code] = returned.get(row.item_code, 0) + abs(row.qty)
        lines = []
        for row in si.items:
            left = row.qty - returned.get(row.item_code, 0)
            returned[row.item_code] = max(returned.get(row.item_code, 0) - row.qty, 0)
            if left > 0:
                lines.append((row.name, row.item_code, left))
        keep, problems = trim(lines, wanted)
        if problems:
            say(f"FAILED: {'; '.join(problems)}; nothing written")
            return 1
        by_item = {}
        for row in si.items:
            if row.name in keep:
                by_item[row.item_code] = by_item.get(row.item_code, 0) + keep[row.name]
        say(f"site {site}: {'APPLY (drafts only)' if apply else 'DRY RUN (reading only)'}; {si.company} -> {si.customer}: {invoice}, shop's {pi}")
        for item, qty in sorted(by_item.items()):
            say(f"   back to {si.company}: {item} x {-qty:g}")
        if not apply:
            frappe.db.rollback()
            say("Nothing was written.")
            return 0
        credit = make_return(frappe, "Sales Invoice", invoice, dict(by_item))
        debit = make_return(frappe, "Purchase Invoice", pi, dict(by_item), bill_no=credit.name)
        frappe.db.commit()
        say(f"   drafts: credit note {credit.name} in {si.company} ({credit.grand_total}), debit note {debit.name} in the shop ({debit.grand_total})")
        if abs((credit.grand_total or 0) - (debit.grand_total or 0)) > 0.005:
            say("   NOTE: the two totals differ; check the taxes on both before submitting")
        say("Nothing was submitted: check the goods went back, then submit both.")
        return 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
