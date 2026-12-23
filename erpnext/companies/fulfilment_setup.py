"""What the shop needs to pack, send and take back customer orders (fulfilment blueprint, 20 Dec 2026).

After ADR-0011 the shop company (Consolidated Businesses) sells, packs and delivers every customer
order, so the places and accounts for it are the shop's. This makes, when missing:

- warehouses of the shop, beside its "Stores" warehouse (the shelf the till and every storefront sell
  from, which this script never touches):
    "Dispatch"           packed orders waiting for a rider or courier;
    "In Transit"         goods on the road (Warehouse Type Transit); when the company already has a
                         transit warehouse, such as ERPNext's own "Goods In Transit", that one is used;
    "Returns Quarantine" goods a customer sent back, until a person has checked them (a rejected
                         warehouse: pick lists skip it, and no till or storefront sells from it);
    "Packaging"          boxes, bags and tape;
- a "Site" box on the Warehouse form: the building a warehouse is in. Several companies keep stock in
  one building, each in its own warehouse (ERPNext takes a warehouse's company as the owner of what
  is in it); the Site says they share the same shelves;
- the cost centre "Fulfilment and delivery" of the shop, for what packing and delivering costs and
  earns;
- the accounts "Courier and Delivery Costs" (expense) and "Cash held by riders" (cash a staff rider
  has collected and not yet handed in);
- the Supplier Group "Contract riders" (riders paid per job are Suppliers; staff riders are Employees).

It leaves Delivery Income alone (delivery_income.py makes it) and changes no order, stock or price.
Stock reservation (a paid order holds its goods, so the till cannot sell them) changes what the till
may sell, so it is switched on only with --reservation, and only when a person decides to.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/fulfilment_setup.py <site>                # dry run
        ../env/bin/python /path/to/fulfilment_setup.py <site> --apply
        ... --company "<company>" (default Consolidated Businesses); --reservation

It never renames, moves or removes anything; a second run changes nothing. With --apply it writes in
one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused or failed, nothing written;
2 finished with things listed for a person.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import Run, say  # noqa: E402

SHOP = "Consolidated Businesses"
SITE_FIELD = "cetech_site"
COST_CENTRE = "Fulfilment and delivery"
COURIER_ACCOUNT = "Courier and Delivery Costs"
RIDER_CASH_ACCOUNT = "Cash held by riders"
RIDERS_GROUP = "Contract riders"

# name -> what the warehouse must be. "type" is the Warehouse Type; "rejected" marks a rejected warehouse.
WAREHOUSES = {
	"Dispatch": {"type": None, "rejected": 0},
	"In Transit": {"type": "Transit", "rejected": 0},
	"Returns Quarantine": {"type": None, "rejected": 1},
	"Packaging": {"type": None, "rejected": 0},
}


# ---------------------------------------------------------------- decisions (no database)


def warehouse_problem(have, want, company):
	"""Why an existing warehouse of this name can't be used as is, or None."""
	if have["company"] != company:
		return f"belongs to {have['company']}"
	if have["is_group"]:
		return "is a group"
	if have["disabled"]:
		return "is switched off"
	if want["type"] and (have.get("warehouse_type") or "") != want["type"]:
		return f"has Warehouse Type {have.get('warehouse_type') or 'empty'}, not {want['type']}"
	if want["rejected"] and not have.get("is_rejected_warehouse"):
		return "is not marked as a rejected warehouse, so pick lists could take unchecked returns from it"
	if not want["rejected"] and have.get("is_rejected_warehouse"):
		return "is marked as a rejected warehouse"
	return None


def account_problem(have, root_type, account_type):
	"""Why an existing account of this name can't be used, or None."""
	if have["is_group"]:
		return "is a group"
	if have["disabled"]:
		return "is switched off"
	if have["root_type"] != root_type:
		return f"is a {have['root_type']} account, not {root_type}"
	if account_type and have.get("account_type") not in (None, "", account_type):
		return f"has the Account Type {have['account_type']}, not {account_type}"
	return None


def full_name(name, abbr):
	return f"{name} - {abbr}"


def parse(argv):
	opts = {"--company": SHOP}
	flags = {"--apply": False, "--reservation": False}
	site = None
	it = iter(argv)
	for a in it:
		if a in flags:
			flags[a] = True
		elif a in opts:
			opts[a] = next(it, "").strip()
			if not opts[a]:
				raise SystemExit(__doc__)
		elif a.startswith("--") or site is not None:
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		else:
			site = a
	if not site:
		raise SystemExit(__doc__)
	return site, flags["--apply"], flags["--reservation"], opts["--company"]


# ---------------------------------------------------------------- steps on the site


def shelf_parent(frappe, company, abbr):
	"""The group the shop's Stores warehouse sits in, else the company's top warehouse group."""
	stores = full_name("Stores", abbr)
	parent = frappe.db.get_value("Warehouse", stores, "parent_warehouse") if frappe.db.exists("Warehouse", stores) else None
	if parent:
		return parent
	parent = frappe.db.get_value("Warehouse", {"company": company, "is_group": 1}, "name", order_by="lft asc")
	if not parent:
		raise SystemExit(f"FAILED: {company} has no warehouse group to put the new warehouses in; nothing kept")
	return parent


def existing_transit(frappe, company):
	"""The company's transit warehouse when it has one (ERPNext's set-up makes "Goods In Transit")."""
	chosen = frappe.get_cached_value("Company", company, "default_in_transit_warehouse")
	if chosen:
		return chosen
	return frappe.db.get_value(
		"Warehouse", {"company": company, "warehouse_type": "Transit", "is_group": 0, "disabled": 0}, "name", order_by="creation asc"
	)


def ensure_warehouses(frappe, run, company, abbr):
	parent = None
	for name, want in WAREHOUSES.items():
		wh = full_name(name, abbr)
		if want["type"] == "Transit":
			transit = existing_transit(frappe, company)
			if transit and transit != wh:
				run.ok(f"transit warehouse {transit} (used instead of making {wh})")
				continue
		have = frappe.db.get_value(
			"Warehouse", wh, ["company", "is_group", "disabled", "warehouse_type", "is_rejected_warehouse"], as_dict=True
		)
		if have:
			problem = warehouse_problem(have, want, company)
			if problem:
				run.differ(f"warehouse {wh}", f"{problem}; left")
			else:
				run.ok(f"warehouse {wh}")
			continue
		parent = parent or shelf_parent(frappe, company, abbr)
		what = f"warehouse {wh} under {parent}"
		if want["type"]:
			what += f", type {want['type']}"
		if want["rejected"]:
			what += ", rejected warehouse (pick lists skip it)"
		run.change(what)
		if run.apply:
			if want["type"] and not frappe.db.exists("Warehouse Type", want["type"]):
				frappe.get_doc({"doctype": "Warehouse Type", "name": want["type"]}).insert()
			frappe.get_doc(
				{
					"doctype": "Warehouse",
					"warehouse_name": name,
					"company": company,
					"parent_warehouse": parent,
					"warehouse_type": want["type"],
					"is_rejected_warehouse": want["rejected"],
					"is_group": 0,
				}
			).insert()


def ensure_site_field(frappe, run):
	if frappe.db.exists("Custom Field", {"dt": "Warehouse", "fieldname": SITE_FIELD}):
		run.ok("field Site on Warehouse")
		return
	run.change("field Site on Warehouse")
	if run.apply:
		from frappe.custom.doctype.custom_field.custom_field import create_custom_field

		create_custom_field(
			"Warehouse",
			{
				"fieldname": SITE_FIELD,
				"label": "Site",
				"fieldtype": "Data",
				"insert_after": "warehouse_name",
				"description": "The building this warehouse is in. Companies that share shelves in one building each have their own warehouse there with the same Site; the warehouse's company owns what is in it.",
			},
		)


def ensure_cost_centre(frappe, run, company, abbr):
	name = full_name(COST_CENTRE, abbr)
	have = frappe.db.get_value("Cost Center", name, ["company", "is_group", "disabled"], as_dict=True)
	if have:
		if have.company != company or have.is_group or have.disabled:
			run.differ(f"cost centre {name}", "belongs to another company, is a group or is switched off; left")
		else:
			run.ok(f"cost centre {name}")
		return
	root = frappe.db.get_value("Cost Center", {"company": company, "is_group": 1}, "name", order_by="lft asc")
	if not root:
		raise SystemExit(f"FAILED: {company} has no cost centre group; nothing kept")
	run.change(f"cost centre {name} under {root}")
	if run.apply:
		frappe.get_doc(
			{
				"doctype": "Cost Center",
				"cost_center_name": COST_CENTRE,
				"company": company,
				"parent_cost_center": root,
				"is_group": 0,
			}
		).insert()


def group_beside(frappe, company, account):
	return account and frappe.db.get_value("Account", account, "parent_account")


def expense_group(frappe, company):
	"""Indirect Expenses of the company, else the group of its Default Cost of Goods Sold."""
	found = frappe.db.get_value("Account", {"company": company, "account_name": "Indirect Expenses", "is_group": 1}, "name")
	return found or group_beside(frappe, company, frappe.get_cached_value("Company", company, "default_expense_account"))


def ensure_account(frappe, run, company, abbr, name, root_type, account_type, parent):
	have = frappe.db.get_value(
		"Account",
		{"company": company, "account_name": name},
		["name", "is_group", "disabled", "root_type", "account_type"],
		as_dict=True,
	)
	if have:
		problem = account_problem(have, root_type, account_type)
		if problem:
			run.differ(f"account {have.name}", f"{problem}; left")
		else:
			run.ok(f"account {have.name}")
		return
	if not parent:
		raise SystemExit(f"FAILED: found no {root_type.lower()} group of {company} for {name}; nothing kept")
	run.change(f"account {full_name(name, abbr)} under {parent}" + (f", type {account_type}" if account_type else ""))
	if run.apply:
		frappe.get_doc(
			{
				"doctype": "Account",
				"company": company,
				"account_name": name,
				"parent_account": parent,
				"account_type": account_type,
				"is_group": 0,
			}
		).insert()


def ensure_riders_group(frappe, run):
	if frappe.db.exists("Supplier Group", RIDERS_GROUP):
		run.ok(f"supplier group {RIDERS_GROUP}")
		return
	parent = frappe.db.get_value("Supplier Group", {"is_group": 1}, "name", order_by="lft asc")
	run.change(f"supplier group {RIDERS_GROUP}" + (f" under {parent}" if parent else ""))
	if run.apply:
		frappe.get_doc(
			{"doctype": "Supplier Group", "supplier_group_name": RIDERS_GROUP, "parent_supplier_group": parent, "is_group": 0}
		).insert()


def ensure_reservation(frappe, run):
	if frappe.db.get_single_value("Stock Settings", "enable_stock_reservation"):
		run.ok("Stock Settings: stock reservation on")
		return
	run.change("Stock Settings: stock reservation on (a reserved order's goods can no longer be sold at the till)")
	if run.apply:
		doc = frappe.get_single("Stock Settings")
		doc.enable_stock_reservation = 1
		doc.save()


def run_all(frappe, run, company, reservation):
	if not frappe.db.exists("Company", company):
		raise SystemExit(f"FAILED: no company {company} on this site; nothing done")
	abbr = frappe.get_cached_value("Company", company, "abbr")
	ensure_warehouses(frappe, run, company, abbr)
	ensure_site_field(frappe, run)
	ensure_cost_centre(frappe, run, company, abbr)
	ensure_account(frappe, run, company, abbr, COURIER_ACCOUNT, "Expense", None, expense_group(frappe, company))
	cash = frappe.get_cached_value("Company", company, "default_cash_account")
	ensure_account(frappe, run, company, abbr, RIDER_CASH_ACCOUNT, "Asset", "Cash", group_beside(frappe, company, cash))
	ensure_riders_group(frappe, run)
	if reservation:
		ensure_reservation(frappe, run)
	else:
		say("Stock Settings: stock reservation not touched (use --reservation to switch it on)")


def main(argv):
	site, apply, reservation, company = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		say(f"site {site}, fulfilment set-up of {company}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			run_all(frappe, run, company, reservation)
		except SystemExit as exc:
			frappe.db.rollback()
			say(str(exc))
			return 1
		except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
			frappe.db.rollback()
			say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}")
			say("Nothing from this run was kept.")
			return 1
		verb = "changes made" if apply else "changes would be made"
		say(f"{'Applied' if apply else 'Dry run'}: {run.changes} {verb}, {run.right} already right, {run.differs} differ.")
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
