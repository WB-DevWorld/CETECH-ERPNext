"""The company that sells Matlao's paid plans, and one Item per plan (Frank, 23 Dec 2026).

Frank, 23 Dec 2026: paying for a Matlao plan goes through Medusa, BPA CETECH GLOBAL LTD sells the
plans, and the money goes into the same Paystack account as the shop's. The plans are services: no
stock, no delivery. The shop (Consolidated Businesses) sells no plan, and this company sells no goods
and supplies nothing to the shop, so it gets no internal Customer or Supplier (business_companies.py).

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/plan_seller.py <site>            # dry run: reads only
        ../env/bin/python /path/to/plan_seller.py <site> --apply    # makes what is missing

Options: --company "<name>=<ABBR>" (default "BPA CETECH GLOBAL LTD=BPA"; ERPNext never lets the
abbreviation change once the company has entries, so settle it first); --shop "<name>" (default
Consolidated Businesses: its chart of accounts is copied).

What it makes, when missing (it never renames, moves or removes anything; a second run changes nothing):
  1. the Company: currency GHS, country Ghana, chart of accounts copied from the shop's, so it has
     its own Paystack Clearing account. ERPNext makes "Stores - BPA" and "Main - BPA" itself. Its Tax
     ID stays empty: Frank types the real one;
  2. one Item per plan, not kept in stock, sold and not bought, with the company's warehouse and cost
     centre as its defaults, and the company as its Owning business where the site has that field;
  3. the Sales Channel "Matlao plans".

Listed for a person, and left: an Item with a plan's code that is kept in stock or disabled, the
company under another abbreviation, a missing Paystack Clearing account.

Then, by hand or with the other scripts:
  - VAT: ../tax/company_tax.py <site> --company "BPA CETECH GLOBAL LTD" --apply (then --vat off if the
    company is not registered);
  - the store app: on the Medusa connection, a Sales Channel line for Medusa's "Matlao plans" with
    this Sales Channel and NO sales surface; and a Paystack payment line for this company;
  - Medusa: the company's name, warehouse and cost centre, as printed at the end;
  - finance: plan money arrives with the shop's in one Paystack account, so the shop owes this company
    its part. Settle it between the two companies' books.

With --apply it writes in one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused
or failed, nothing written; 2 finished with things listed for a person.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import Run, ensure_companies, parse_businesses, say  # noqa: E402

SHOP = "Consolidated Businesses"
SELLER = ("BPA CETECH GLOBAL LTD", "BPA")
# The codes Medusa sends as the variant's SKU (CETECH_Medusa, docs/handover/MATLAO-PLAN-PAYMENTS.md).
# How often a plan is paid (monthly, yearly) is on the order line at Medusa, not in the code.
PLANS = (
	("MATLAO-PLAN-BASIC", "Matlao Basic plan"),
	("MATLAO-PLAN-PLUS", "Matlao Plus plan"),
	("MATLAO-PLAN-PRO", "Matlao Pro plan"),
	("MATLAO-PLAN-MAX", "Matlao Max plan"),
	("MATLAO-PLAN-ULTRA", "Matlao Ultra plan"),
)
CHANNEL = "Matlao plans"
OWNER_FIELD = "owning_company"
PAYSTACK_ACCOUNT = "Paystack Clearing"
ITEM_GROUPS = ("Services", "All Item Groups")
UNITS = ("Nos", "Unit")


# ---------------------------------------------------------------- decisions (no database)


def item_plan(have, defaults, want):
	"""What an Item of a plan needs. have: its row (None when there is none); defaults: its Item
	Defaults row for the seller (None when there is none); want: {field: value} of that row.

	Returns (what, fields, why): "make"; "differs" with why; "complete" with the empty default fields
	to fill; or "right". A value staff typed is never changed."""
	if not have:
		return "make", dict(want), None
	if have.get("is_stock_item"):
		return "differs", {}, "it is kept in stock; a plan is not. Use another Item or a person changes it"
	if have.get("disabled"):
		return "differs", {}, "it is disabled"
	empty = {field: value for field, value in want.items() if not (defaults or {}).get(field)}
	return ("complete", empty, None) if empty else ("right", {}, None)


def first_there(wanted, there):
	return next((name for name in wanted if name in there), None)


# ---------------------------------------------------------------- steps on the site


def ensure_items(frappe, run, company, abbr):
	made = bool(frappe.db.exists("Company", company))
	want = {"default_warehouse": f"Stores - {abbr}", "selling_cost_center": f"Main - {abbr}"}
	if made:
		for doctype, name in (("Warehouse", want["default_warehouse"]), ("Cost Center", want["selling_cost_center"])):
			if not frappe.db.exists(doctype, name):
				raise SystemExit(f"FAILED: {company} has no {doctype} {name}; nothing kept")
	group = first_there(ITEM_GROUPS, set(frappe.get_all("Item Group", pluck="name")))
	unit = first_there(UNITS, set(frappe.get_all("UOM", filters={"enabled": 1}, pluck="name")))
	if not group or not unit:
		raise SystemExit("FAILED: no Item Group or unit to give the plans; nothing kept")
	owned = frappe.db.has_column("Item", OWNER_FIELD)
	for code, title in PLANS:
		have = frappe.db.get_value("Item", code, ["is_stock_item", "disabled"], as_dict=True)
		row = frappe.db.get_value(
			"Item Default", {"parent": code, "company": company}, ["name", *want], as_dict=True
		)
		what, fields, why = item_plan(have, row, want)
		if what == "right":
			run.ok(f"Item {code}")
		elif what == "differs":
			run.differ(f"Item {code}", why)
		elif what == "make":
			run.change(f"Item {code} ({title}), group {group}, unit {unit}, not kept in stock")
			if run.apply:
				doc = {
					"doctype": "Item",
					"item_code": code,
					"item_name": title,
					"description": f"{title}, paid on matlao.com. A service: nothing is delivered.",
					"item_group": group,
					"stock_uom": unit,
					"is_stock_item": 0,
					"is_sales_item": 1,
					"is_purchase_item": 0,
					"item_defaults": [{"company": company, **want}],
				}
				if owned:
					doc[OWNER_FIELD] = company
				frappe.get_doc(doc).insert()
		else:
			run.change(f"Item {code}: defaults for {company} ({', '.join(fields)})")
			if run.apply:
				doc = frappe.get_doc("Item", code)
				target = next((d for d in doc.item_defaults if d.company == company), None)
				if target is None:
					target = doc.append("item_defaults", {"company": company})
				target.update(fields)
				if owned and not doc.get(OWNER_FIELD):
					doc.set(OWNER_FIELD, company)
				doc.save()


def ensure_channel(frappe, run):
	if not frappe.db.exists("DocType", "Sales Channel"):
		run.differ(f"Sales Channel {CHANNEL}", "this site's store app has no Sales Channel yet; run again after its update")
		return
	if frappe.db.exists("Sales Channel", CHANNEL):
		run.ok(f"Sales Channel {CHANNEL}")
		return
	run.change(f"Sales Channel {CHANNEL}")
	if run.apply:
		frappe.get_doc({"doctype": "Sales Channel", "channel_name": CHANNEL}).insert()


def check_paystack(frappe, run, shop, company):
	"""The account the chart copy brings: looked for in the shop when the company is not there yet."""
	there = company if frappe.db.exists("Company", company) else shop
	if frappe.db.exists("Account", {"company": there, "account_name": PAYSTACK_ACCOUNT, "is_group": 0}):
		run.ok(f"account {PAYSTACK_ACCOUNT} in {there}")
	else:
		run.differ(f"account {PAYSTACK_ACCOUNT} in {there}", f'missing; copy_accounts.py <site> --to "{there}" makes it')


def run_all(frappe, run, shop, company, abbr):
	if not frappe.db.exists("Company", shop):
		raise SystemExit(f"FAILED: no shop company {shop} on this site; nothing done")
	before = run.differs
	ensure_companies(frappe, run, shop, [(company, abbr)], "existing")
	if run.differs > before:
		return  # another abbreviation: its warehouse and cost centre have other names, so stop here
	check_paystack(frappe, run, shop, company)
	ensure_items(frappe, run, company, abbr)
	ensure_channel(frappe, run)
	say(f'For Medusa: company "{company}", warehouse "Stores - {abbr}", cost centre "Main - {abbr}".')
	if not (frappe.db.exists("Company", company) and frappe.db.get_value("Company", company, "tax_id")):
		say(f"{company} has no Tax ID: Frank types the real one on the Company form.")


def parse(argv):
	site, apply, shop, seller = None, False, SHOP, SELLER
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a == "--shop":
			shop = next(it, "") or SHOP
		elif a == "--company":
			pairs = parse_businesses(next(it, ""))
			if len(pairs) != 1:
				raise SystemExit("--company takes one Name=ABBR")
			seller = pairs[0]
		elif a.startswith("--"):
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		elif site is None:
			site = a
		else:
			raise SystemExit(__doc__)
	if not site:
		raise SystemExit(__doc__)
	if seller[0] == shop:
		raise SystemExit("the shop does not sell the plans; name another company")
	return site, apply, shop, seller


def main(argv):
	site, apply, shop, (company, abbr) = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		say(f"site {site}, plans sold by {company} ({abbr}): {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			run_all(frappe, run, shop, company, abbr)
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
