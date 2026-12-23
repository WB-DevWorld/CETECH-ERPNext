"""Books counted goods in the company that owns them, and sells them to the shop, as drafts (ADR-0011).

Frank, 23 Dec 2026: the goods of the 26 December launch belong to CETECH Ghana, and the shop
(Consolidated Businesses) sells them, so they must be counted, booked and sold to the shop first.
Three steps, each run once the drafts of the one before were checked and submitted by a person:

  --step count     a draft Stock Reconciliation in the owner's company: the counted quantity and cost
                   of each item, in "Stores - <abbr>". The other side is the company's Temporary Opening
                   account, not a profit or loss; the accountant may change it on the draft;
  --step sell      a draft Sales Invoice from the owner to the shop, taking the goods out of its stock.
                   Price: the retail price before VAT, less the shop's commission (transfer_prices.py),
                   for one stock unit of the item. Counts are in that unit too: 10 rolls of 11 yards
                   of an item stocked by the yard are 110;
  --step receive   the shop's draft Purchase Invoice for each such submitted Sales Invoice, putting the
                   goods into the shop's "Stores - <abbr>".

Nothing is submitted here, and an item already on a draft or done is not put on another.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/launch_stock.py <site> --list counted.csv --step count            # dry run
        ../env/bin/python /path/to/launch_stock.py <site> --list counted.csv --step count --apply    # drafts

The list is a CSV with the columns item_code, counted, cost, to_shop: the quantity counted, what one
cost the owner, and how many of them the shop buys (empty or 0: none). It holds costs, so it never
goes in a repository.

Options: --owner "<company>" (default CETECH Ghana); --shop "<company>" (default Consolidated
Businesses); --retail "<price list>" (default Standard Selling, prices with VAT inside).

Needs business_companies.py (internal Customer and Supplier) and company_tax.py for both companies,
run again after it, so that the invoice carries VAT. Exit codes: 0 finished; 1 refused or failed,
nothing written; 2 finished with items listed for a person.
"""

import csv
import os
import sys
from decimal import Decimal, InvalidOperation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import COMMISSION_FIELD, SHOP, TRANSFER_LIST, Run, say  # noqa: E402
from transfer_prices import read_prices, shop_vat_on, transfer_price  # noqa: E402

OWNER = "CETECH Ghana"
RETAIL = "Standard Selling"
STEPS = ("count", "sell", "receive")
COLUMNS = ("item_code", "counted", "cost", "to_shop")


# ---------------------------------------------------------------- decisions (no database)


def read_rows(rows):
	"""rows: dicts of the CSV. Returns {item: (counted, cost, to_shop)}; refuses the whole list on any bad row."""
	out, problems = {}, []
	for number, row in enumerate(rows, 2):
		item = (row.get("item_code") or "").strip()
		if not item and not any((value or "").strip() for value in row.values() if isinstance(value, str)):
			continue
		try:
			counted, cost, to_shop = (Decimal((row.get(name) or "0").strip() or "0") for name in COLUMNS[1:])
		except InvalidOperation:
			problems.append(f"line {number}: a quantity or cost is not a number")
			continue
		if not item:
			problems.append(f"line {number}: no item_code")
		elif item in out:
			problems.append(f"line {number}: {item} is listed twice")
		elif not all(value.is_finite() for value in (counted, cost, to_shop)) or counted <= 0 or cost <= 0 or to_shop < 0:
			problems.append(f"line {number}: {item} needs a count and a cost above 0")
		elif to_shop > counted:
			problems.append(f"line {number}: {item} sells {to_shop} to the shop, but {counted} were counted")
		else:
			out[item] = (counted, cost, to_shop)
	if problems or not out:
		raise SystemExit("REFUSED: " + ("; ".join(problems) or "the list has no items") + ". Nothing done")
	return out


def count_plan(rows, there, taken, costs):
	"""there: {item: quantity in the owner's stores}; costs: {item: the cost of one on record there}.
	taken: {item: the draft count or the sale to the shop it is already on}. Returns (book, right, listed).

	Goods in stock at a cost of 0 are booked again with the cost of the list: sold as they are, they would
	show the whole price as profit. Another cost than the list's is left for a person."""
	book, right, listed = [], [], []
	for item, (counted, cost, _to_shop) in rows.items():
		now = Decimal(str(there.get(item, 0)))
		on_record = Decimal(str(costs.get(item) or 0))
		if item in taken:
			listed.append((item, f"already on {taken[item]}"))
		elif now == counted and on_record and abs(on_record - cost) > Decimal("0.005"):
			listed.append((item, "the count is right, but its cost on record is not the one in the list"))
		elif now == counted and on_record:
			right.append(item)
		else:
			book.append(item)
	return book, right, listed


def sell_plan(rows, there, prices, sold, unclear=None):
	"""Returns (lines [(item, quantity, price)], right, listed). sold: {item: Sales Invoice already made};
	unclear: {item: why its price can't be told}."""
	lines, right, listed = [], [], []
	for item, (_counted, _cost, to_shop) in rows.items():
		if not to_shop:
			continue
		if item in sold:
			right.append((item, sold[item]))
		elif item not in prices:
			listed.append((item, (unclear or {}).get(item, "no retail price for its stock unit")))
		elif Decimal(str(there.get(item, 0))) < to_shop:
			listed.append((item, f"{there.get(item, 0):g} in the owner's stores, {to_shop} to sell; submit the count first"))
		else:
			lines.append((item, to_shop, prices[item]))
	return lines, right, listed


def parse(argv):
	opts = {"--list": "", "--step": "", "--owner": OWNER, "--shop": SHOP, "--retail": RETAIL}
	site, apply = None, False
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a in opts:
			opts[a] = next(it, "").strip()
		elif a.startswith("--") or site is not None:
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		else:
			site = a
	if not site or opts["--step"] not in STEPS or not all(opts.values()):
		raise SystemExit(__doc__)
	return site, apply, opts


# ---------------------------------------------------------------- steps on the site


def stores(frappe, company):
	name = f"Stores - {frappe.get_cached_value('Company', company, 'abbr')}"
	if not frappe.db.exists("Warehouse", {"name": name, "company": company, "is_group": 0, "disabled": 0}):
		raise SystemExit(f"FAILED: no warehouse {name} in use; nothing done")
	return name


def in_stock(frappe, warehouse, items, field="actual_qty"):
	return {
		r.item_code: r[field]
		for r in frappe.get_all("Bin", filters={"warehouse": warehouse, "item_code": ["in", items]}, fields=["item_code", field])
	}


def on_documents(frappe, doctype, items, **filters):
	"""{item: document} for the items on documents of this kind that match."""
	parents = frappe.get_all(doctype, filters=filters, pluck="name")
	if not parents:
		return {}
	rows = frappe.get_all(
		f"{doctype} Item",
		filters={"parent": ["in", parents], "parenttype": doctype, "item_code": ["in", items]},
		fields=["item_code", "parent"],
	)
	return {r.item_code: r.parent for r in rows}


def check_items(frappe, rows):
	"""Only plain stock Items in use, with no batches or serial numbers, which a count sheet does not give."""
	found = {
		r.name: r
		for r in frappe.get_all(
			"Item",
			filters={"name": ["in", list(rows)]},
			fields=["name", "disabled", "is_stock_item", "has_variants", "has_batch_no", "has_serial_no"],
		)
	}
	bad = []
	for item in rows:
		r = found.get(item)
		if not r:
			bad.append(f"{item} is not an Item here")
		elif r.disabled or not r.is_stock_item or r.has_variants:
			bad.append(f"{item} is switched off, not kept in stock, or a template")
		elif r.has_batch_no or r.has_serial_no:
			bad.append(f"{item} needs batch or serial numbers")
	if bad:
		raise SystemExit("REFUSED: " + "; ".join(bad) + ". Nothing done")


def internal(frappe, doctype, represents, partner):
	flag = "is_internal_customer" if doctype == "Customer" else "is_internal_supplier"
	for name in frappe.get_all(doctype, filters={flag: 1, "represents_company": represents, "disabled": 0}, pluck="name"):
		if frappe.db.exists("Allowed To Transact With", {"parenttype": doctype, "parent": name, "company": partner}):
			return name
	raise SystemExit(f"FAILED: no internal {doctype} for {represents} that may trade with {partner}; run business_companies.py first")


def step_count(frappe, run, rows, owner, shop):
	warehouse = stores(frappe, owner)
	account = frappe.db.get_value("Account", {"company": owner, "account_type": "Temporary", "is_group": 0, "disabled": 0})
	if not account:
		raise SystemExit(f"FAILED: {owner} has no Temporary Opening account; nothing done")
	# Goods already sold to the shop left this stock, so their old count must not be booked again.
	customer = internal(frappe, "Customer", shop, owner)
	taken = on_documents(frappe, "Sales Invoice", list(rows), company=owner, customer=customer, docstatus=["<", 2], is_return=0)
	taken.update(on_documents(frappe, "Stock Reconciliation", list(rows), company=owner, docstatus=0))
	costs = in_stock(frappe, warehouse, list(rows), "valuation_rate")
	book, right, listed = count_plan(rows, in_stock(frappe, warehouse, list(rows)), taken, costs)
	for item in right:
		run.ok(f"{item}: the count is already in {warehouse}")
	for item, why in listed:
		run.differ(item, why)
	for item in book:
		run.change(f"{item}: {rows[item][0]} in {warehouse}")
	if book and run.apply:
		doc = frappe.get_doc(
			{
				"doctype": "Stock Reconciliation",
				"company": owner,
				"purpose": "Stock Reconciliation",
				"expense_account": account,
				"cost_center": frappe.get_cached_value("Company", owner, "cost_center"),
				"items": [
					{"item_code": i, "warehouse": warehouse, "qty": float(rows[i][0]), "valuation_rate": float(rows[i][1])}
					for i in book
				],
			}
		).insert()
		say(f"draft made: Stock Reconciliation {doc.name}, against {account}")


def step_sell(frappe, run, rows, owner, shop, retail):
	from erpnext.accounts.party import set_taxes
	from erpnext.controllers.accounts_controller import get_taxes_and_charges
	from frappe.utils import nowdate

	warehouse = stores(frappe, owner)
	customer = internal(frappe, "Customer", shop, owner)
	commission = frappe.db.get_value("Company", owner, COMMISSION_FIELD)
	if commission is None:
		raise SystemExit(f"FAILED: {owner} has no Shop commission %; run business_companies.py first; nothing done")
	vat_inside = shop_vat_on(frappe, shop)
	retail_rows, unclear = read_prices(frappe, retail, rows)
	prices = {item: transfer_price(r["price_list_rate"], commission, vat_inside) for item, r in retail_rows.items()}
	sold = on_documents(frappe, "Sales Invoice", list(rows), company=owner, customer=customer, docstatus=["<", 2], is_return=0)
	lines, right, listed = sell_plan(rows, in_stock(frappe, warehouse, list(rows)), prices, sold, unclear)
	for item, invoice in right:
		run.ok(f"{item}: on {invoice}")
	for item, why in listed:
		run.differ(item, why)
	for item, qty, price in lines:
		run.change(f"{item}: {qty} to {shop} at {price} before VAT")
	if lines and run.apply:
		template = set_taxes(
			customer, "Customer", nowdate(), owner, frappe.db.get_value("Customer", customer, "customer_group")
		)
		doc = frappe.get_doc(
			{
				"doctype": "Sales Invoice",
				"company": owner,
				"customer": customer,
				"currency": frappe.get_cached_value("Company", owner, "default_currency"),
				"selling_price_list": TRANSFER_LIST,
				"update_stock": 1,
				"set_warehouse": warehouse,
				"ignore_pricing_rule": 1,
				"taxes_and_charges": template,
				"taxes": get_taxes_and_charges("Sales Taxes and Charges Template", template) if template else [],
				"items": [
					{"item_code": i, "qty": float(q), "rate": float(p), "price_list_rate": float(p), "warehouse": warehouse}
					for i, q, p in lines
				],
			}
		).insert()
		if not doc.total_taxes_and_charges and shop_vat_on(frappe, owner):
			raise SystemExit(f"FAILED: {owner} charges VAT, but this sale would carry none; run company_tax.py for it first; nothing kept")
		say(f"draft made: Sales Invoice {doc.name}, {doc.net_total} + tax {doc.total_taxes_and_charges} = {doc.grand_total}")


def step_receive(frappe, run, rows, owner, shop):
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_inter_company_purchase_invoice

	warehouse = stores(frappe, shop)
	internal(frappe, "Supplier", owner, shop)
	customer = internal(frappe, "Customer", shop, owner)
	waiting = on_documents(frappe, "Sales Invoice", list(rows), company=owner, customer=customer, docstatus=0)
	for name in sorted(set(waiting.values())):
		run.differ(name, "still a draft; submit it first")
	invoices = on_documents(frappe, "Sales Invoice", list(rows), company=owner, customer=customer, docstatus=1, is_return=0)
	for name in sorted(set(invoices.values())):
		have = frappe.db.get_value("Purchase Invoice", {"inter_company_invoice_reference": name, "docstatus": ["<", 2]})
		if have:
			run.ok(f"{name}: the shop has {have}")
			continue
		run.change(f"{name}: the shop's Purchase Invoice, into {warehouse}")
		if run.apply:
			doc = make_inter_company_purchase_invoice(name)
			doc.update_stock = 1
			doc.set_warehouse = warehouse
			doc.bill_no = name
			for row in doc.items:
				row.warehouse = warehouse
			doc.insert()
			total = frappe.db.get_value("Sales Invoice", name, "grand_total")
			say(f"draft made: Purchase Invoice {doc.name}, {doc.net_total} + tax {doc.total_taxes_and_charges} = {doc.grand_total}")
			if abs(doc.grand_total - total) > 0.005:
				raise SystemExit(f"FAILED: the purchase would come to {doc.grand_total}, and {name} is {total}: the two companies' tax set-up differs; nothing kept")


def run_step(frappe, run, step, rows, owner, shop, retail):
	for company in (owner, shop):
		if not frappe.db.exists("Company", company):
			raise SystemExit(f"FAILED: no company {company} on this site; nothing done")
	check_items(frappe, rows)
	if step == "count":
		step_count(frappe, run, rows, owner, shop)
	elif step == "sell":
		step_sell(frappe, run, rows, owner, shop, retail)
	else:
		step_receive(frappe, run, rows, owner, shop)


def main(argv):
	site, apply, opts = parse(argv)
	with open(opts["--list"], encoding="utf-8-sig", newline="") as handle:
		reader = csv.DictReader(handle)
		if not set(COLUMNS) <= set(reader.fieldnames or ()):
			say(f"REFUSED: the list needs the columns {', '.join(COLUMNS)}. Nothing done")
			return 1
		try:
			rows = read_rows(list(reader))
		except SystemExit as exc:
			say(str(exc))
			return 1
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		say(f"site {site}, step {opts['--step']}, {len(rows)} items: {'APPLY (drafts only)' if apply else 'DRY RUN (reading only)'}")
		try:
			run_step(frappe, run, opts["--step"], rows, opts["--owner"], opts["--shop"], opts["--retail"])
		except SystemExit as exc:
			frappe.db.rollback()
			say(str(exc))
			return 1
		except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
			frappe.db.rollback()
			say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}")
			say("Nothing from this run was kept.")
			return 1
		say(f"{'Put on drafts' if apply else 'Dry run'}: {run.changes}, {run.right} already right, {run.differs} listed for a person.")
		if apply:
			frappe.db.commit()
		else:
			frappe.db.rollback()
			say("Nothing was written.")
		return 2 if run.differs else 0
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
