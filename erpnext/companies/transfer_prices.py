"""The price each business charges the shop: "Shop transfer (before VAT)" (ADR-0011).

Frank, 20 Dec 2026: the shop resells and keeps 3% of the retail price before VAT, editable per company
("Shop commission %" on the Company form; card answer "Shop resells, keeps 3% (as built)"). For each
item whose "Owning business" is a company other than the shop, this script sets its Item Price on
"Shop transfer (before VAT)" to

    retail price before VAT x (1 - that company's Shop commission % / 100), to the cent

where the retail price is the item's price on the shop's retail list ("Standard Selling (incl. VAT)",
VAT inside) divided by 1.20 (VAT 15% + NHIL 2.5% + GETFund 2.5% on one base) while the shop's VAT is
on, or taken as it is when the shop's VAT is off. A list whose prices are before VAT is named with
--retail and --retail-before-vat.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/transfer_prices.py <site>            # dry run: the prices it would set
        ../env/bin/python /path/to/transfer_prices.py <site> --apply

Options: --shop "<name>" (default Consolidated Businesses); --retail "<price list>"; --retail-before-vat.

It is safe to run again after any change of retail prices or commission: a price already right is left,
one that differs is set again (this list is worked out, never typed by hand), and an item with an
owner but no retail price, or an owner with no commission set, is listed and left. Items without an
owner, or owned by the shop, are not touched. Exit codes: 0 finished; 1 refused or failed, nothing
written; 2 finished with items listed for a person.
"""

import sys
from decimal import ROUND_HALF_UP, Decimal

SHOP = "Consolidated Businesses"
RETAIL = "Standard Selling (incl. VAT)"
TRANSFER_LIST = "Shop transfer (before VAT)"
OWNER_FIELD = "owning_company"
COMMISSION_FIELD = "shop_commission_percent"
INCLUDED_TAX = Decimal("1.20")  # VAT 15% + NHIL 2.5% + GETFund 2.5%, one base (Act 1151, from 1 Jan 2026)
EXCLUSIVE = "Exclusive - Ghana Standard Sales 2026"
CENT = Decimal("0.01")


def say(text):
	print(text, flush=True)


def transfer_price(retail, commission, vat_inside):
	"""The transfer price, to the cent. retail: the shelf price; commission: percent kept by the shop."""
	net = Decimal(str(retail))
	if vat_inside:
		net = net / INCLUDED_TAX
	return (net * (Decimal(100) - Decimal(str(commission))) / Decimal(100)).quantize(CENT, rounding=ROUND_HALF_UP)


def plan(items, retail_prices, commissions, transfer_prices, vat_inside, templates=()):
	"""items: {item: owner}; retail_prices / transfer_prices: {item: rate}; commissions: {company: % or None};
	templates: items with variants, which ERPNext gives no Item Price (their variants are priced).

	Returns (sets, right, listed): sets [(item, old or None, new)], right [item], listed [(item, why)]."""
	sets, right, listed = [], [], []
	for item, owner in sorted(items.items()):
		if item in templates:
			listed.append((item, "a template; ERPNext prices its variants, not the template"))
			continue
		commission = commissions.get(owner)
		if commission is None:
			listed.append((item, f"{owner} has no Shop commission % set"))
			continue
		if item not in retail_prices:
			listed.append((item, "no retail price on the shop's list"))
			continue
		new = transfer_price(retail_prices[item], commission, vat_inside)
		old = transfer_prices.get(item)
		if old is not None and Decimal(str(old)).quantize(CENT) == new:
			right.append(item)
		else:
			sets.append((item, old, new))
	return sets, right, listed


def shop_vat_on(frappe, shop):
	abbr = frappe.get_cached_value("Company", shop, "abbr")
	name = f"{EXCLUSIVE} - {abbr}"
	if not frappe.db.exists("Sales Taxes and Charges Template", name):
		return True
	return not frappe.db.get_value("Sales Taxes and Charges Template", name, "disabled")


def run(frappe, shop, retail, before_vat, apply):
	for doctype, name in (("Company", shop), ("Price List", retail), ("Price List", TRANSFER_LIST)):
		if not frappe.db.exists(doctype, name):
			raise SystemExit(f"FAILED: no {doctype} {name}; nothing done")
	if not frappe.db.has_column("Item", OWNER_FIELD) or not frappe.db.has_column("Company", COMMISSION_FIELD):
		raise SystemExit("FAILED: run receipt_templates.py and business_companies.py first (Owning business, Shop commission %); nothing done")
	vat_inside = (not before_vat) and shop_vat_on(frappe, shop)
	say(f"retail list {retail}: " + ("VAT inside, divided by 1.20" if vat_inside else "taken as before VAT"))
	items = {
		r.name: r.get(OWNER_FIELD)
		for r in frappe.get_all("Item", filters={OWNER_FIELD: ["is", "set"], "disabled": 0}, fields=["name", OWNER_FIELD])
		if r.get(OWNER_FIELD) != shop
	}
	# Staging rehearsal, 20 Dec 2026: 8 template Items had a retail price (imported), and ERPNext
	# refuses an Item Price on a template, so --apply failed. Templates are listed and left.
	templates = set(frappe.get_all("Item", filters={"has_variants": 1, "name": ["in", list(items) or [""]]}, pluck="name"))
	def prices(price_list):
		return {
			r.item_code: r.price_list_rate
			for r in frappe.get_all("Item Price", filters={"price_list": price_list, "item_code": ["in", list(items) or [""]]}, fields=["item_code", "price_list_rate"])
		}
	owners = set(items.values())
	commissions = {c: frappe.db.get_value("Company", c, COMMISSION_FIELD) for c in owners}
	commissions = {c: (v if v not in (None, "") else None) for c, v in commissions.items()}
	sets, right, listed = plan(items, prices(retail), commissions, prices(TRANSFER_LIST), vat_inside, templates)
	for item, old, new in sets:
		say(f"{item} ({items[item]}, {commissions[items[item]]}%): {old if old is not None else 'none'} -> {new}: {'set' if apply else 'would be set'}")
		if apply:
			name = frappe.db.get_value("Item Price", {"price_list": TRANSFER_LIST, "item_code": item})
			if name:
				frappe.db.set_value("Item Price", name, "price_list_rate", float(new))
			else:
				frappe.get_doc({"doctype": "Item Price", "price_list": TRANSFER_LIST, "item_code": item, "price_list_rate": float(new)}).insert()
	for item, why in listed:
		say(f"{item}: LISTED ({why}); left")
	say(f"{'Applied' if apply else 'Dry run'}: {len(sets)} {'set' if apply else 'would be set'}, {len(right)} already right, {len(listed)} listed.")
	return 2 if listed else 0


def parse(argv):
	site, apply, shop, retail, before_vat = None, False, SHOP, RETAIL, False
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a == "--shop":
			shop = next(it, "") or SHOP
		elif a == "--retail":
			retail = next(it, "") or RETAIL
		elif a == "--retail-before-vat":
			before_vat = True
		elif a.startswith("--"):
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		elif site is None:
			site = a
		else:
			raise SystemExit(__doc__)
	if not site:
		raise SystemExit(__doc__)
	return site, apply, shop, retail, before_vat


def main(argv):
	site, apply, shop, retail, before_vat = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		say(f"site {site}, shop {shop}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			code = run(frappe, shop, retail, before_vat, apply)
		except SystemExit as exc:
			frappe.db.rollback()
			say(str(exc))
			return 1
		except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
			frappe.db.rollback()
			say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}")
			say("Nothing from this run was kept.")
			return 1
		if apply:
			frappe.db.commit()
		else:
			frappe.db.rollback()
			say("Nothing was written.")
		return code
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
