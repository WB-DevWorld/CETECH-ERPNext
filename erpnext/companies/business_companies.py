"""The businesses that supply the shop: their ERPNext companies and the inter-company link to the shop.

Frank, 20 Dec 2026 ("We will go with E and E2"): Consolidated Businesses is the shop company. It owns
the till and sells everything on the shared shelves, at the till and online, on its own invoices. Seven
businesses are companies of their own that supply the shop: KingSales, FLAIROC, Matlao Supplier,
Majestic Mane, DesignJenius, Fullfix and Cosmic Electronics. Two stay cost centres of the shop
(erpnext/consolidated/business_split.py). The review behind this: docs/adr/0011-shop-company-sells.md.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/business_companies.py <site>            # dry run: reads only
        ../env/bin/python /path/to/business_companies.py <site> --apply    # makes what is missing
        ../env/bin/python /path/to/business_companies.py <site> --apply --adopt  # also turns an ordinary
            # Customer or Supplier that has a company's name into its internal one (a dry run lists them)

Options: --shop "<name>" (default Consolidated Businesses); --businesses "Name=ABBR,Name=ABBR" (default
the seven below with their abbreviations; "none" makes no company and links only those that exist, see
--also: for goods CETECH Ghana sells to the shop before the seven are made); --chart standard (the companies get ERPNext's Standard chart
of accounts instead of a copy of the shop's chart, the default); --no-tax-id (no placeholder Tax ID,
step 7: for production, where a receipt would print it; the company then has none until a person types it).

What it makes, when missing (it never renames, moves or removes anything; a second run changes nothing):
  1. one Company per business: currency GHS, country Ghana, chart of accounts copied from the shop's
     company (or ERPNext's Standard). ERPNext makes the company's warehouses, cost centre and default
     accounts itself. It takes any account of the kind Bank or Cash as the default, also one for money
     that somebody else holds ("... held by ..."), so the script then gives the new company the same
     default as the shop, or another account of its own, and never a "held by" one;
  2. the price list "Shop transfer (before VAT)", for buying and selling, in GHS: the price each
     business charges the shop, one Item Price per item (items belong to one business each);
  3. the groups "Internal" under All Customer Groups and All Supplier Groups;
  4. one internal Customer for the shop (Represents Company = the shop), allowed to trade with every
     business company and with CETECH Ghana: each sells to the shop through it. One already there is
     used;
  5. one internal Supplier per business and one for CETECH Ghana (Represents Company = that company),
     allowed to trade with the shop: the shop buys from it through it. One already there is used.
     CETECH Ghana is never made here (it exists, with its own till); --also "A,B" names other
     existing companies that supply the shop, --also "" none;
  6. both get "Shop transfer (before VAT)" as their price list when they have none;
  7. a placeholder Tax ID (C0000000001 to C0000000007) on each of the seven companies whose Tax ID is
     empty (Frank, 20 Dec 2026: dummy TINs for now); never over a value staff typed. Replace before
     production;
  8. the field "Shop commission %" on the Company form, and 3 on each supplying company that has no
     value yet (Frank, 20 Dec 2026: "Use 3% for now, it should be editable"). A value staff have
     typed is never changed.

ERPNext then offers "Make Inter Company Purchase Invoice" on each business's invoice to the shop, and
the reverse for returns. VAT is not set here. Frank, 20 Dec 2026: every company starts VAT-registered, easy to switch. After
this script, for each company: erpnext/tax/company_tax.py <site> --company "<name>" --apply (VAT on);
later --vat off / --vat on switches one company.

With --apply it writes in one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused
or failed, nothing written; 2 finished with differences listed (left as they are, for a person).
"""

import sys

SHOP = "Consolidated Businesses"
BUSINESSES = (
	# abbreviations chosen by Frank, 20 Dec 2026
	("KingSales", "KINGSALES"),
	("FLAIROC", "FLAIROC"),
	("Matlao Supplier", "MATSUP"),
	("Majestic Mane", "MAJESTIC"),
	("DesignJenius", "DESIGNJ"),
	("Fullfix", "FULLFIX"),
	("Cosmic Electronics", "COSMIC"),
)
# Companies that already exist and also supply the shop, beside selling from their own tills (Frank,
# 20 Dec 2026: the shop's till sells CETECH Ghana goods too; every item copied from the old production
# belongs to CETECH Ghana). Linked to the shop like the seven; never made here.
ALSO_SUPPLY = ("CETECH Ghana",)
# Frank, 20 Dec 2026: "set them all up as vat-registered ... use any dummy tin". Placeholders in the
# Ghana TIN shape (letter + 10 digits), given only to a company whose Tax ID is empty and never over a
# real one. Replace each with the real TIN on the Company form before production: tills print it.
DUMMY_TINS = {
	"KingSales": "C0000000001",
	"FLAIROC": "C0000000002",
	"Matlao Supplier": "C0000000003",
	"Majestic Mane": "C0000000004",
	"DesignJenius": "C0000000005",
	"Fullfix": "C0000000006",
	"Cosmic Electronics": "C0000000007",
}
TRANSFER_LIST = "Shop transfer (before VAT)"
# Frank, 20 Dec 2026: the shop keeps 3% for now, editable later. Kept per supplying company, on the
# Company form, so staff change it there; the transfer price is the shop's retail price before VAT less
# this share.
COMMISSION_FIELD = "shop_commission_percent"
COMMISSION_DEFAULT = 3.0
INTERNAL_GROUP = "Internal"
CURRENCY = "GHS"
COUNTRY = "Ghana"


def say(text):
	print(text, flush=True)


# ---------------------------------------------------------------- decisions (no database)


def company_plan(wanted, existing):
	"""wanted: [(name, abbr)]; existing: {company name: abbr} of the site.

	Returns (make, right, differs): companies to make [(name, abbr)], names already right, and
	[(name, why)] for a person: a company there with another abbreviation, or an abbreviation that
	another company already uses (ERPNext requires them unique)."""
	make, right, differs = [], [], []
	used = {abbr.upper(): name for name, abbr in existing.items() if abbr}
	for name, abbr in wanted:
		if name in existing:
			if (existing[name] or "").upper() == abbr.upper():
				right.append(name)
			else:
				differs.append((name, f"there with abbreviation {existing[name]}, not {abbr}; left"))
			continue
		other = used.get(abbr.upper())
		if other:
			differs.append((name, f"abbreviation {abbr} is used by {other}; not made, choose another"))
			continue
		used[abbr.upper()] = name
		make.append((name, abbr))
	return make, right, differs


def held_by_somebody_else(account_name):
	return " held by " in f" {account_name} ".lower()


def own_default(names, at_the_shop):
	"""The default Bank or Cash account of a new company, by account name without the abbreviation.

	names: its accounts of that kind, in the chart's order; at_the_shop: the shop's own default. The same
	one as at the shop where it is there, else the first of its own; never one that somebody else holds.
	None when it has only such accounts: then a person chooses."""
	own = [n for n in names if not held_by_somebody_else(n)]
	return at_the_shop if at_the_shop in own else (own[0] if own else None)


def missing_rows(have, want):
	"""Companies in want that the Allowed To Transact With rows (have) do not list yet, in want's order."""
	have = set(have)
	return [c for c in want if c not in have]


def parse_businesses(text):
	if text.strip().lower() == "none":
		return []
	out = []
	for part in text.split(","):
		part = part.strip()
		if not part:
			continue
		if "=" not in part:
			raise SystemExit(f"--businesses wants Name=ABBR pairs, not {part!r}")
		name, abbr = (p.strip() for p in part.split("=", 1))
		if not name or not abbr or len(abbr) > 10:
			raise SystemExit(f"--businesses: bad pair {part!r}")
		out.append((name, abbr))
	if not out:
		raise SystemExit("--businesses names no business")
	return out


# ---------------------------------------------------------------- the run


class Run:
	def __init__(self, apply, adopt=False):
		self.apply = apply
		self.adopt = adopt
		self.changes = self.right = self.differs = 0

	def change(self, text):
		self.changes += 1
		say(f"{text}: {'made' if self.apply else 'would be made'}")

	def ok(self, text):
		self.right += 1
		say(f"{text}: right")

	def differ(self, text, why):
		self.differs += 1
		say(f"{text}: DIFFERS ({why})")


def ensure_companies(frappe, run, shop, wanted, chart):
	existing = dict(frappe.get_all("Company", fields=["name", "abbr"], as_list=True))
	make, right, differs = company_plan(wanted, existing)
	for name in right:
		run.ok(f"company {name} ({existing[name]})")
	for name, why in differs:
		run.differ(f"company {name}", why)
	for name, abbr in make:
		basis = "ERPNext's Standard chart" if chart == "standard" else f"a copy of {shop}'s chart"
		run.change(f"company {name} ({abbr}), GHS, Ghana, {basis}")
		if run.apply:
			doc = {
				"doctype": "Company",
				"company_name": name,
				"abbr": abbr,
				"default_currency": CURRENCY,
				"country": COUNTRY,
			}
			if chart == "standard":
				doc.update({"create_chart_of_accounts_based_on": "Standard Template", "chart_of_accounts": "Standard"})
			else:
				doc.update({"create_chart_of_accounts_based_on": "Existing Company", "existing_company": shop})
			frappe.get_doc(doc).insert()
			own_defaults(frappe, name, shop)
	# the companies the parties are set up for: those there (right, or with another abbreviation) and
	# those made now (or, in a dry run, that would be)
	made = {n for n, _ in make}
	return [n for n, _ in wanted if n in existing or n in made]


def own_defaults(frappe, company, shop):
	"""Give a company made just now a default bank and cash account of its own (own_default)."""
	for field, kind in (("default_bank_account", "Bank"), ("default_cash_account", "Cash")):
		accounts = frappe.get_all(
			"Account",
			filters={"company": company, "account_type": kind, "is_group": 0, "disabled": 0},
			fields=["name", "account_name"],
			order_by="lft",
		)
		by_name = {a.account_name: a.name for a in accounts}
		shops = frappe.db.get_value("Company", shop, field)
		chosen = own_default(list(by_name), frappe.db.get_value("Account", shops, "account_name") if shops else None)
		given, wanted = frappe.db.get_value("Company", company, field), by_name.get(chosen)
		if given != wanted:
			frappe.db.set_value("Company", company, field, wanted)
			# ERPNext has also put its choice on the way of paying "Cash" for this company
			if given and wanted:
				frappe.db.set_value("Mode of Payment Account", {"company": company, "default_account": given}, "default_account", wanted)
		say(f"  {company}: {field.replace('_', ' ')} {wanted or 'none, a person chooses'}")


def ensure_price_list(frappe, run):
	row = frappe.db.get_value("Price List", TRANSFER_LIST, ["buying", "selling", "currency", "enabled"], as_dict=True)
	if not row:
		run.change(f"price list {TRANSFER_LIST} (buying and selling, {CURRENCY})")
		if run.apply:
			frappe.get_doc(
				{"doctype": "Price List", "price_list_name": TRANSFER_LIST, "currency": CURRENCY, "buying": 1, "selling": 1, "enabled": 1}
			).insert()
		return
	if row.buying and row.selling and row.currency == CURRENCY and row.enabled:
		run.ok(f"price list {TRANSFER_LIST}")
	else:
		run.differ(f"price list {TRANSFER_LIST}", "must be enabled, buying and selling, in GHS; left for a person")


def ensure_group(frappe, run, doctype, field, root):
	if frappe.db.exists(doctype, INTERNAL_GROUP):
		if frappe.db.get_value(doctype, INTERNAL_GROUP, "is_group"):
			run.differ(f"{doctype} {INTERNAL_GROUP}", "it is a group; internal parties need a non-group; left")
		else:
			run.ok(f"{doctype} {INTERNAL_GROUP}")
		return
	run.change(f"{doctype} {INTERNAL_GROUP} under {root}")
	if run.apply:
		frappe.get_doc({"doctype": doctype, field: INTERNAL_GROUP, "parent_" + frappe.scrub(doctype): root, "is_group": 0}).insert()


# The shop's Inter Company Purchase Invoice is made from the business's Sales Invoice, with no
# Purchase Order or Receipt before it. Where Buying Settings require them (staging and production
# do), each internal Supplier is allowed without them; outside suppliers still need both.
WITHOUT_ORDER_AND_RECEIPT = (
	"allow_purchase_invoice_creation_without_purchase_order",
	"allow_purchase_invoice_creation_without_purchase_receipt",
)


def _unticked(doc, doctype):
	return [f for f in WITHOUT_ORDER_AND_RECEIPT if doctype == "Supplier" and doc.meta.has_field(f) and not doc.get(f)]


def _party(frappe, doctype, flag, represents):
	return frappe.db.get_value(doctype, {flag: 1, "represents_company": represents, "disabled": 0}, "name")


def ensure_party(frappe, run, doctype, represents, allowed):
	"""One internal Customer or Supplier representing `represents`, allowed to trade with `allowed`."""
	flag = "is_internal_customer" if doctype == "Customer" else "is_internal_supplier"
	name = _party(frappe, doctype, flag, represents)
	if not name and frappe.db.exists(doctype, represents):
		# An ordinary Customer or Supplier of the same name already exists (staging and production
		# have Suppliers KingSales and Fullfix, made by staff in Nov 2026). Making a new one would
		# clash on the name, so it is only used with --adopt, keeping its Item Supplier rows.
		have = frappe.db.get_value(
			doctype, represents, [flag, "represents_company", "disabled"], as_dict=True
		)
		if have.get(flag) and have.represents_company and have.represents_company != represents:
			run.differ(f"{doctype} {represents}", f"internal, but represents {have.represents_company}; left")
			return
		if not run.adopt:
			run.differ(
				f"{doctype} {represents}",
				"an ordinary one of this name exists; run with --adopt to make it the internal "
				f"{doctype} (its group becomes {INTERNAL_GROUP}, its item rows stay), or rename it first",
			)
			return
		run.change(f"{doctype} {represents} (exists): made the internal {doctype} of {represents} (allowed: {', '.join(allowed)})")
		if run.apply:
			doc = frappe.get_doc(doctype, represents)
			doc.set(flag, 1)
			doc.represents_company = represents
			doc.set(frappe.scrub(doctype) + "_group", INTERNAL_GROUP)
			doc.disabled = 0
			if not doc.default_price_list:
				doc.default_price_list = TRANSFER_LIST
			for c in missing_rows([r.company for r in doc.companies], allowed):
				doc.append("companies", {"company": c})
			for field in _unticked(doc, doctype):
				doc.set(field, 1)
			doc.save()
		return
	if not name:
		label = f"internal {doctype} {represents} (allowed: {', '.join(allowed)})"
		run.change(label)
		if run.apply:
			doc = {
				"doctype": doctype,
				frappe.scrub(doctype) + "_name": represents,
				frappe.scrub(doctype) + "_type": "Company",
				flag: 1,
				"represents_company": represents,
				frappe.scrub(doctype) + "_group": INTERNAL_GROUP,
				"default_price_list": TRANSFER_LIST,
				"companies": [{"company": c} for c in allowed],
			}
			if doctype == "Customer":
				doc["territory"] = frappe.db.get_single_value("Selling Settings", "territory") or "All Territories"
			else:
				doc.update(dict.fromkeys(WITHOUT_ORDER_AND_RECEIPT, 1))
			frappe.get_doc(doc).insert()
		return
	doc = frappe.get_doc(doctype, name)
	add = missing_rows([r.company for r in doc.companies], allowed)
	no_list = not doc.default_price_list
	unticked = _unticked(doc, doctype)
	if not add and not no_list and not unticked:
		run.ok(f"internal {doctype} {name} (represents {represents})")
		return
	if add:
		run.change(f"internal {doctype} {name}: allowed to trade with {', '.join(add)}")
	if no_list:
		run.change(f"internal {doctype} {name}: price list {TRANSFER_LIST}")
	if unticked:
		run.change(f"internal {doctype} {name}: Purchase Invoice allowed without Purchase Order and Receipt")
	if run.apply:
		for c in add:
			doc.append("companies", {"company": c})
		if no_list:
			doc.default_price_list = TRANSFER_LIST
		for field in unticked:
			doc.set(field, 1)
		doc.save()


def ensure_tins(frappe, run, names):
	for name in names:
		dummy = DUMMY_TINS.get(name)
		if not dummy:
			continue
		have = frappe.db.get_value("Company", name, "tax_id") if frappe.db.exists("Company", name) else None
		if have:
			run.ok(f"{name}: Tax ID {'placeholder ' if have in DUMMY_TINS.values() else ''}{have}")
			continue
		run.change(f"{name}: placeholder Tax ID {dummy} (replace with the real TIN before production)")
		if run.apply:
			frappe.db.set_value("Company", name, "tax_id", dummy)


def ensure_commission(frappe, run, companies):
	if not frappe.db.exists("Custom Field", {"dt": "Company", "fieldname": COMMISSION_FIELD}):
		run.change("field Shop commission % on Company")
		if run.apply:
			from frappe.custom.doctype.custom_field.custom_field import create_custom_field

			create_custom_field(
				"Company",
				{
					"fieldname": COMMISSION_FIELD,
					"label": "Shop commission %",
					"fieldtype": "Percent",
					"insert_after": "default_currency",
					"description": "When this company supplies the shop (Consolidated Businesses): the share of the shop's retail price before VAT that the shop keeps. The transfer price is the rest.",
				},
			)
	else:
		run.ok("field Shop commission % on Company")
	have_field = run.apply or frappe.db.has_column("Company", COMMISSION_FIELD)
	for name in companies:
		value = frappe.db.get_value("Company", name, COMMISSION_FIELD) if have_field and frappe.db.exists("Company", name) else None
		if value:
			run.ok(f"{name}: shop commission {value}%")
			continue
		run.change(f"{name}: shop commission {COMMISSION_DEFAULT:g}%")
		if run.apply:
			frappe.db.set_value("Company", name, COMMISSION_FIELD, COMMISSION_DEFAULT)


def run_all(frappe, run, shop, wanted, chart, also=ALSO_SUPPLY, tax_ids=True):
	if not frappe.db.exists("Company", shop):
		raise SystemExit(f"FAILED: no shop company {shop} on this site; nothing done")
	shop_currency = frappe.get_cached_value("Company", shop, "default_currency")
	if shop_currency != CURRENCY:
		raise SystemExit(f"FAILED: {shop} keeps its books in {shop_currency}, not {CURRENCY}; nothing done")
	companies = ensure_companies(frappe, run, shop, wanted, chart)
	for name in also:
		if frappe.db.exists("Company", name):
			run.ok(f"company {name} (exists; supplies the shop too)")
			if name not in companies:
				companies.append(name)
		else:
			run.differ(f"company {name}", "not on this site; not linked")
	ensure_price_list(frappe, run)
	ensure_group(frappe, run, "Customer Group", "customer_group_name", "All Customer Groups")
	ensure_group(frappe, run, "Supplier Group", "supplier_group_name", "All Supplier Groups")
	if companies:
		ensure_party(frappe, run, "Customer", shop, companies)
	for name in companies:
		ensure_party(frappe, run, "Supplier", name, [shop])
	if tax_ids:
		ensure_tins(frappe, run, [n for n, _ in wanted if n in companies])
	ensure_commission(frappe, run, companies)
	say("Next, for each company: company_tax.py <site> --company \"<name>\" --apply (VAT on; --vat off/on switches).")


def parse(argv):
	site, apply, shop, wanted, chart, also = None, False, SHOP, list(BUSINESSES), "existing", list(ALSO_SUPPLY)
	adopt, tax_ids = False, True
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a == "--adopt":
			adopt = True
		elif a == "--no-tax-id":
			tax_ids = False
		elif a == "--shop":
			shop = next(it, "") or SHOP
		elif a == "--businesses":
			wanted = parse_businesses(next(it, ""))
		elif a == "--also":
			also = [n.strip() for n in next(it, "").split(",") if n.strip()]
		elif a == "--chart":
			chart = next(it, "")
			if chart not in ("standard", "existing"):
				raise SystemExit("--chart takes standard or existing")
		elif a.startswith("--"):
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		elif site is None:
			site = a
		else:
			raise SystemExit(__doc__)
	if not site:
		raise SystemExit(__doc__)
	if shop in [n for n, _ in wanted] or shop in also:
		raise SystemExit("the shop cannot be one of the businesses")
	also = [n for n in also if n not in dict(wanted)]
	return site, apply, shop, wanted, chart, also, adopt, tax_ids


def main(argv):
	site, apply, shop, wanted, chart, also, adopt, tax_ids = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply, adopt)
	try:
		say(f"site {site}, shop {shop}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			run_all(frappe, run, shop, wanted, chart, also, tax_ids)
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
