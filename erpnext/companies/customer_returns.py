"""A customer's return to the shop, held apart until a person has checked it (fulfilment blueprint, 20 Dec 2026).

Refund rule (Matlao returns draft, approved by Frank 23 Dec 2026): 14 days for a change of mind,
returned goods checked within 5 working days, money back within 2 days after. Returned goods must not
go back on the shelf before they are checked, so this script works in two steps, drafts only:

1. **The return** (`--invoice`): for the shop's Sales Invoice (till or online) and the items and
   quantities named, a draft **credit note** against it. Where the invoice moved the stock itself,
   the credit note brings the goods into "Returns Quarantine" (fulfilment_setup.py makes it). Where a
   Delivery Note moved them, a draft **return Delivery Note** brings them into "Returns Quarantine"
   and the credit note carries the money only.
2. **After the check** (`--checked`): a draft Stock Entry for the items named: to the shelf
   ("Stores") when they can be sold again (`--to-shelf`), or out of stock as unsellable
   (`--write-off`, to the company's Stock Adjustment Account).

The refund itself is ERPNext's own: a person pays the credit note (Payment Entry), as in the staff
guide. Nothing is submitted here; a second run makes new drafts, so look for open drafts first.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/customer_returns.py <site> --invoice ACC-SINV-2027-00031 --return "PIM-000123=1"
        ../env/bin/python /path/to/customer_returns.py <site> --checked "PIM-000123=1" --to-shelf
        ../env/bin/python /path/to/customer_returns.py <site> --checked "PIM-000124=1" --write-off
        ... --apply; --company "<company>" (default Consolidated Businesses)

Exit codes: 0 finished; 1 refused or failed, nothing written.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from returns import make_return, parse_lines, say, trim  # noqa: E402

SHOP = "Consolidated Businesses"
QUARANTINE = "Returns Quarantine"
SHELF = "Stores"
USAGE = (
	'usage: customer_returns.py <site> --invoice <Sales Invoice> --return "ITEM=QTY,..." [--apply]\n'
	'       customer_returns.py <site> --checked "ITEM=QTY,..." (--to-shelf | --write-off) [--apply]\n'
	'       ... [--company "<company>"]'
)


# ---------------------------------------------------------------- decisions (no database)


def parse(argv):
	got = {"site": None, "invoice": None, "return": None, "checked": None, "company": SHOP, "apply": False, "where": None}
	it = iter(argv)
	for arg in it:
		try:
			if arg == "--apply":
				got["apply"] = True
			elif arg in ("--to-shelf", "--write-off"):
				if got["where"]:
					raise SystemExit("choose --to-shelf or --write-off, not both")
				got["where"] = arg[2:]
			elif arg == "--invoice":
				got["invoice"] = next(it).strip()
			elif arg == "--return":
				got["return"] = parse_lines(next(it))
			elif arg == "--checked":
				got["checked"] = parse_lines(next(it))
			elif arg == "--company":
				got["company"] = next(it).strip()
			elif arg.startswith("--"):
				raise SystemExit(f"unknown option {arg}\n{USAGE}")
			elif got["site"] is None:
				got["site"] = arg
			else:
				raise SystemExit("one site only")
		except StopIteration as error:
			raise SystemExit(f"{arg} needs a value") from error
	if not got["site"] or not got["company"]:
		raise SystemExit(USAGE)
	step_one = got["invoice"] or got["return"]
	step_two = got["checked"] or got["where"]
	if step_one and step_two:
		raise SystemExit("a return and a check are two runs: one at a time\n" + USAGE)
	if step_one and not (got["invoice"] and got["return"]):
		raise SystemExit("--invoice and --return go together\n" + USAGE)
	if step_two and not (got["checked"] and got["where"]):
		raise SystemExit("--checked needs --to-shelf or --write-off\n" + USAGE)
	if not (step_one or step_two):
		raise SystemExit(USAGE)
	return got


def left_to_return(items, already):
	"""items: [(row id, item, qty sold)]; already: {item: qty returned before}. Rows with what is left."""
	gone = dict(already)
	lines = []
	for row, item, qty in items:
		used = min(gone.get(item, 0), qty)
		gone[item] = gone.get(item, 0) - used
		if qty - used > 0:
			lines.append((row, item, qty - used))
	return lines


def stock_route(update_stock, delivery_notes):
	"""How the goods come back: "invoice" (the credit note moves them), "delivery note", or "none"."""
	if update_stock:
		return "invoice"
	return "delivery note" if delivery_notes else "none"


def stock_entry_plan(where, company_abbr):
	"""(Stock Entry Type, from warehouse, to warehouse) for the check's outcome."""
	quarantine = f"{QUARANTINE} - {company_abbr}"
	if where == "to-shelf":
		return "Material Transfer", quarantine, f"{SHELF} - {company_abbr}"
	return "Material Issue", quarantine, None


# ---------------------------------------------------------------- steps on the site


def quarantine_of(frappe, company):
	abbr = frappe.get_cached_value("Company", company, "abbr")
	wh = f"{QUARANTINE} - {abbr}"
	if not frappe.db.exists("Warehouse", wh):
		raise SystemExit(f"FAILED: no warehouse {wh}; run fulfilment_setup.py --apply first")
	return wh, abbr


def into_quarantine(doc, wh):
	for row in doc.items:
		if row.get("warehouse") is not None:
			row.warehouse = wh
	if doc.meta.has_field("set_warehouse"):
		doc.set_warehouse = wh


def the_return(frappe, got):
	invoice, wanted, apply = got["invoice"], got["return"], got["apply"]
	si = frappe.get_doc("Sales Invoice", invoice)
	if si.docstatus != 1 or si.is_return:
		raise SystemExit(f"FAILED: {invoice} is not a submitted sale; nothing written")
	if si.company != got["company"]:
		raise SystemExit(f"FAILED: {invoice} is a sale of {si.company}, not {got['company']}; nothing written")
	wh, _ = quarantine_of(frappe, si.company)
	before = {}
	earlier = frappe.get_all("Sales Invoice", filters={"return_against": invoice, "docstatus": ["<", 2]}, pluck="name")
	for row in frappe.get_all(
		"Sales Invoice Item", filters={"parenttype": "Sales Invoice", "parent": ["in", earlier or [""]]}, fields=["item_code", "qty"]
	):
		before[row.item_code] = before.get(row.item_code, 0) + abs(row.qty)
	lines = left_to_return([(r.name, r.item_code, r.qty) for r in si.items], before)
	keep, problems = trim(lines, wanted)
	if problems:
		raise SystemExit(f"FAILED: {'; '.join(problems)} (drafts count as returned); nothing written")
	by_item, notes = {}, set()
	for row in si.items:
		if row.name in keep:
			by_item[row.item_code] = by_item.get(row.item_code, 0) + keep[row.name]
			if row.get("delivery_note"):
				notes.add(row.delivery_note)
	route = stock_route(si.update_stock, notes)
	say(f"{'APPLY (drafts only)' if apply else 'DRY RUN (reading only)'}: return from {si.customer} on {invoice}")
	for item, qty in sorted(by_item.items()):
		say(f"   {item} x {-qty:g} into {wh}" if route != "none" else f"   {item} x {-qty:g} (money only)")
	if route == "none":
		say("   NOTE: no stock moved on this sale (no Delivery Note found); the credit note carries the money only")
	if len(notes) > 1:
		raise SystemExit(f"FAILED: these items left on {len(notes)} Delivery Notes; return them one note at a time; nothing written")
	if not apply:
		return
	if route == "delivery note":
		dn_name = notes.pop()
		dn = return_draft(frappe, "Delivery Note", dn_name, dict(by_item), wh)
		say(f"   draft return Delivery Note {dn.name} (goods into {wh})")
	credit = return_draft(frappe, "Sales Invoice", invoice, dict(by_item), wh if route == "invoice" else None)
	say(f"   draft credit note {credit.name} ({credit.grand_total})")
	say("Nothing was submitted: receive the goods, submit the return, then pay the refund from the credit note.")


def return_draft(frappe, doctype, name, by_item, wh):
	"""make_return in returns.py, with the goods sent to the quarantine warehouse."""
	if wh is None:
		return make_return(frappe, doctype, name, by_item)
	from erpnext.controllers import sales_and_purchase_return as spr

	original = spr.make_return_doc

	def with_quarantine(*args, **kwargs):
		doc = original(*args, **kwargs)
		into_quarantine(doc, wh)
		return doc

	spr.make_return_doc = with_quarantine
	try:
		return make_return(frappe, doctype, name, by_item)
	finally:
		spr.make_return_doc = original


def the_check(frappe, got):
	company, wanted, where, apply = got["company"], got["checked"], got["where"], got["apply"]
	if not frappe.db.exists("Company", company):
		raise SystemExit(f"FAILED: no company {company}; nothing written")
	wh, abbr = quarantine_of(frappe, company)
	purpose, source, target = stock_entry_plan(where, abbr)
	if target and not frappe.db.exists("Warehouse", target):
		raise SystemExit(f"FAILED: no warehouse {target}; nothing written")
	problems = []
	for item, qty in sorted(wanted.items()):
		held = frappe.db.get_value("Bin", {"item_code": item, "warehouse": source}, "actual_qty") or 0
		if held < qty:
			problems.append(f"{item}: {held:g} in {source}, not {qty:g}")
	if problems:
		raise SystemExit(f"FAILED: {'; '.join(problems)}; nothing written")
	say(f"{'APPLY (draft only)' if apply else 'DRY RUN (reading only)'}: {purpose} from {source}" + (f" to {target}" if target else " (written off)"))
	for item, qty in sorted(wanted.items()):
		say(f"   {item} x {qty:g}")
	if not apply:
		return
	doc = frappe.get_doc(
		{
			"doctype": "Stock Entry",
			"stock_entry_type": purpose,
			"company": company,
			"from_warehouse": source,
			"to_warehouse": target,
			"remarks": "Checked customer return: " + ("back on the shelf" if target else "unsellable, written off"),
			"items": [
				{"item_code": item, "qty": qty, "s_warehouse": source, "t_warehouse": target} for item, qty in sorted(wanted.items())
			],
		}
	)
	doc.flags.ignore_permissions = True
	doc.insert()
	say(f"   draft Stock Entry {doc.name}. Nothing was submitted: a person checks it and submits it.")


def main(argv):
	got = parse(argv)
	import frappe

	frappe.init(site=got["site"], sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		say(f"site {got['site']}, customer returns of {got['company']}")
		(the_return if got["invoice"] else the_check)(frappe, got)
		if got["apply"]:
			frappe.db.commit()
		else:
			frappe.db.rollback()
			say("Nothing was written.")
		return 0
	except SystemExit as exc:
		frappe.db.rollback()
		say(str(exc))
		return 1
	except Exception as exc:  # noqa: BLE001 - one line for the person running it, nothing kept
		frappe.db.rollback()
		say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}; nothing written")
		return 1
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
