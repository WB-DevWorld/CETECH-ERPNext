"""Intl Buyers Company: the company that sells in US dollars, with its books in dollars (Frank, 24 Dec 2026).

Frank, 24 Dec 2026: "Intl Buyers Company is a company that behaves the same as Consolidated Businesses
in every where but its prices are in US dollars", and it "also sells on Matlao". Anyone anywhere may buy
from it, in Ghana too: the currency tells the two sellers apart, not the customer's country. So it buys
goods from the supplying businesses as the shop does (ADR-0011), holds them in its own warehouse, and
sells them on its own invoices. A unit is in one company's warehouse at a time, so the same unit is not
sold twice.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/international_seller.py <site>            # dry run: reads only
        ../env/bin/python /path/to/international_seller.py <site> --apply    # makes what is missing

Options: --company "<name>=<ABBR>" (default "Intl Buyers Company=INTL"; the abbreviation becomes part of
every account, warehouse and cost centre name, so settle it before the first --apply); --suppliers
"A,B" (default CETECH Ghana; each one not on the site is listed and left).

What it makes, when missing (it never renames, moves or removes anything; a second run changes nothing):
  1. the Company: currency USD, country Ghana, ERPNext's Standard chart of accounts. Not a copy of the
     shop's chart: ERPNext copies each account's currency too, and these books would hold cedi accounts.
     ERPNext makes "Stores - INTL" and "Main - INTL" itself. Its Tax ID stays empty for Frank;
  2. the price list "International Selling (USD)", for selling: what a customer who buys in dollars pays;
  3. its internal Customer, allowed to buy from each supplier, and this company added to each supplier's
     internal Supplier, both on "Shop transfer (before VAT)" (business_companies.py makes that list and
     the "Internal" groups, and must have run first);
  4. the account "Creditors (GHS)", and on each supplier's internal Supplier, this company with that
     account: suppliers invoice it in cedis, and ERPNext refuses a cedi invoice on the dollar account.
     The Supplier's empty billing currency becomes GHS, which ERPNext asks for with such an account.

Listed for a person, and left: the company there in another currency or under another abbreviation, and
no US dollar to cedi rate for today (Currency Exchange). Suppliers invoice it in cedis, so an invoice
needs that day's rate; ERPNext's own free source has no cedi rate.

Not settled here, on purpose: its tax (what it charges on a sale in Ghana and on an export, and what it
reclaims, is for the accountant), its payment account (it depends on whether cards are charged in dollars or cedis), the
prices themselves, and anything at Medusa.

With --apply it writes in one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused
or failed, nothing written; 2 finished with things listed for a person.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import (  # noqa: E402
	ALSO_SUPPLY,
	COUNTRY,
	CURRENCY,
	INTERNAL_GROUP,
	TRANSFER_LIST,
	Run,
	company_plan,
	ensure_party,
	parse_businesses,
	say,
)

SELLER = ("Intl Buyers Company", "INTL")
DOLLARS = "USD"
PRICE_LIST = "International Selling (USD)"
CEDI_PAYABLE = f"Creditors ({CURRENCY})"


# ---------------------------------------------------------------- decisions (no database)


def books_problem(currency):
	"""Why a company already there cannot be this seller, or None. ERPNext fixes the currency of the
	books once a company has entries, so another one is for a person."""
	return None if currency == DOLLARS else f"its books are in {currency}, not {DOLLARS}; left"


def list_problem(row):
	"""Why a price list already there cannot be used, or None."""
	if row.get("currency") == DOLLARS and row.get("selling") and row.get("enabled"):
		return None
	return f"must be enabled, for selling, in {DOLLARS}; left for a person"


# ---------------------------------------------------------------- steps on the site


def ensure_company(frappe, run, company, abbr):
	"""True when the company is there (or was made, or a dry run would make it) as it should be."""
	existing = dict(frappe.get_all("Company", fields=["name", "abbr"], as_list=True))
	make, right, differs = company_plan([(company, abbr)], existing)
	if differs:
		run.differ(f"company {company}", differs[0][1])
		return False
	if right:
		why = books_problem(frappe.db.get_value("Company", company, "default_currency"))
		if why:
			run.differ(f"company {company}", why)
			return False
		run.ok(f"company {company} ({abbr}), {DOLLARS}")
		return True
	run.change(f"company {company} ({abbr}), {DOLLARS}, {COUNTRY}, ERPNext's Standard chart")
	if run.apply:
		frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": company,
				"abbr": abbr,
				"default_currency": DOLLARS,
				"country": COUNTRY,
				"create_chart_of_accounts_based_on": "Standard Template",
				"chart_of_accounts": "Standard",
			}
		).insert()
	return True


def ensure_price_list(frappe, run):
	row = frappe.db.get_value("Price List", PRICE_LIST, ["currency", "selling", "enabled"], as_dict=True)
	if row:
		why = list_problem(row)
		run.differ(f"price list {PRICE_LIST}", why) if why else run.ok(f"price list {PRICE_LIST}")
		return
	run.change(f"price list {PRICE_LIST} (selling, {DOLLARS})")
	if run.apply:
		frappe.get_doc(
			{"doctype": "Price List", "price_list_name": PRICE_LIST, "currency": DOLLARS, "selling": 1, "enabled": 1}
		).insert()


def ensure_cedi_payable(frappe, run, company):
	"""The payable account in cedis, beside the company's own in dollars. Returns its name, or None
	when it is not there (a dry run, or one a person has to look at)."""
	filters = {"company": company, "account_name": CEDI_PAYABLE}
	have = frappe.db.get_value("Account", filters, ["name", "account_type", "account_currency", "is_group"], as_dict=True)
	if have:
		if have.account_type == "Payable" and have.account_currency == CURRENCY and not have.is_group:
			run.ok(f"account {have.name}")
			return have.name
		run.differ(f"account {have.name}", f"must be a payable account in {CURRENCY}; left for a person")
		return None
	run.change(f"account {CEDI_PAYABLE} in {company}, payable, {CURRENCY}")
	if not run.apply:
		return None
	own = frappe.db.get_value("Company", company, "default_payable_account")
	doc = frappe.get_doc(
		{
			"doctype": "Account",
			"company": company,
			"account_name": CEDI_PAYABLE,
			"parent_account": frappe.db.get_value("Account", own, "parent_account"),
			"account_type": "Payable",
			"account_currency": CURRENCY,
		}
	).insert()
	return doc.name


def ensure_supplier_account(frappe, run, supplier, company, account):
	"""The company's cedi payable account on one internal Supplier; an account there already is left."""
	name = frappe.db.get_value(
		"Supplier", {"is_internal_supplier": 1, "represents_company": supplier, "disabled": 0}, "name"
	)
	have = name and frappe.db.get_value(
		"Party Account", {"parenttype": "Supplier", "parent": name, "company": company}, "account"
	)
	if have:
		if have == account:
			run.ok(f"internal Supplier {supplier}: account {have}")
		else:
			run.differ(f"internal Supplier {supplier}", f"its account for {company} is {have}; left")
		return
	if run.apply and not (name and account):
		return  # already listed: the Supplier or the account is for a person
	billed_in = name and frappe.db.get_value("Supplier", name, "default_currency")
	if billed_in and billed_in != CURRENCY:
		run.differ(f"internal Supplier {supplier}", f"its billing currency is {billed_in}, not {CURRENCY}; left")
		return
	run.change(f"internal Supplier {supplier}: account {CEDI_PAYABLE} for {company}, billed in {CURRENCY}")
	if run.apply:
		doc = frappe.get_doc("Supplier", name)
		doc.default_currency = CURRENCY
		doc.append("accounts", {"company": company, "account": account})
		doc.save()


def check_rate(frappe, run):
	today = frappe.utils.nowdate()
	if any(
		frappe.db.exists("Currency Exchange", {"date": today, "from_currency": a, "to_currency": b})
		for a, b in ((DOLLARS, CURRENCY), (CURRENCY, DOLLARS))
	):
		run.ok(f"{DOLLARS} to {CURRENCY} rate for {today}")
	else:
		run.differ(f"{DOLLARS} to {CURRENCY} rate for {today}", "none; a person adds it under Currency Exchange")


def run_all(frappe, run, company, abbr, suppliers):
	for doctype, name in (
		("Price List", TRANSFER_LIST),
		("Customer Group", INTERNAL_GROUP),
		("Supplier Group", INTERNAL_GROUP),
	):
		if not frappe.db.exists(doctype, name):
			raise SystemExit(f"FAILED: no {doctype} {name}; run business_companies.py first. Nothing done")
	if not frappe.db.get_value("Currency", DOLLARS, "enabled"):
		raise SystemExit(f"FAILED: the currency {DOLLARS} is switched off on this site; nothing done")
	if not ensure_company(frappe, run, company, abbr):
		return
	ensure_price_list(frappe, run)
	there = [name for name in suppliers if frappe.db.exists("Company", name)]
	for name in suppliers:
		if name not in there:
			run.differ(f"supplier {name}", "no such company on this site; not linked")
	if there:
		ensure_party(frappe, run, "Customer", company, there)
	account = ensure_cedi_payable(frappe, run, company)
	for name in there:
		ensure_party(frappe, run, "Supplier", name, [company])
		ensure_supplier_account(frappe, run, name, company, account)
	check_rate(frappe, run)
	say("Then: fiscal_year.py, its tax with the accountant, its payment account, and its dollar prices.")


def parse(argv):
	site, apply, seller, suppliers = None, False, SELLER, list(ALSO_SUPPLY)
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a == "--company":
			pairs = parse_businesses(next(it, ""))
			if len(pairs) != 1:
				raise SystemExit("--company takes one Name=ABBR")
			seller = pairs[0]
		elif a == "--suppliers":
			suppliers = [n.strip() for n in next(it, "").split(",") if n.strip()]
		elif a.startswith("--"):
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		elif site is None:
			site = a
		else:
			raise SystemExit(__doc__)
	if not site:
		raise SystemExit(__doc__)
	if seller[0] in suppliers:
		raise SystemExit("the company cannot supply itself")
	return site, apply, seller, suppliers


def main(argv):
	site, apply, (company, abbr), suppliers = parse(argv)
	import frappe
	import frappe.utils

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		say(f"site {site}, {company} ({abbr}): {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			run_all(frappe, run, company, abbr, suppliers)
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
