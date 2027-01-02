"""Till receipts the shop can choose: "Shop receipt" and "Shop receipt, by business" (Frank, 20 Dec 2026).

Consolidated Businesses, the shop company, sells every item on the shared shelves on its own invoice
(ADR-0011). Both receipts are under the shop's name, with its TIN and tax lines once:

  Shop receipt              every item together.
  Shop receipt, by business the items grouped under the business that supplies them (the item's
                            "Owning business", or the business cost centre of the line), a subtotal
                            each.

Frank asked on 20 Dec for a receipt with a tax section per business (name, TIN, VAT, E-VAT QR). That
layout belongs to a till where each business invoices the customer itself (option D of the 20 Dec
review). With the shop as the seller, a business's TIN next to tax would read as that business's tax
invoice, so the by-business receipt groups and subtotals but shows the shop's TIN and tax only. When
E-VAT starts, the shop's E-VAT code is added to both.

Run from the bench's `sites` folder, as plain Python (never with bench console):

        ../env/bin/python /path/to/receipt_templates.py <site>             # dry run: reads only
        ../env/bin/python /path/to/receipt_templates.py <site> --apply
        ../env/bin/python /path/to/receipt_templates.py <site> --till "<POS Profile>" --use "Shop receipt, by business" --apply

What it makes, when missing:
  1. the field "Owning business" (Link to Company) on Item: the company that supplies the item to the
     shop. The PIM is to fill it; staff can too. A login kept to one company (a User Permission on
     Company) still finds the item, whoever owns it, because a shop sells goods of several companies;
     a field made before 2 Jan 2027 hides them, and --apply puts that right;
  2. the Print Formats above, for Sales Invoice (what the v16 till makes) and, named "... (POS
     Invoice)", for POS Invoice; each Jinja, not standard, kept in this folder as .html;
  3. with --till and --use: that till's (POS Profile's) print format.

A Print Format that is there but differs from this folder's copy is listed and left; --replace writes
this folder's copy over it. A shop that wants its own design copies one under a new name in ERPNext
(Print Format, Duplicate) and picks it on the till: this script never touches other names.

With --apply it writes in one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused
or failed, nothing written; 2 finished with differences listed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FORMATS = (
	("Shop receipt", "shop_receipt.html"),
	("Shop receipt, by business", "shop_receipt_by_business.html"),
)
DOCTYPES = ("Sales Invoice", "POS Invoice")
OWNER_FIELD = "owning_company"


def say(text):
	print(text, flush=True)


def format_name(title, doctype):
	return title if doctype == "Sales Invoice" else f"{title} ({doctype})"


def wanted_formats():
	out = []
	for title, file in FORMATS:
		with open(os.path.join(HERE, file), encoding="utf-8") as f:
			html = f.read()
		for doctype in DOCTYPES:
			out.append((format_name(title, doctype), doctype, html))
	return out


def same_html(a, b):
	return (a or "").strip() == (b or "").strip()


class Run:
	def __init__(self, apply, replace):
		self.apply, self.replace = apply, replace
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


def ensure_owner_field(frappe, run):
	"""The field names who supplies the goods. It is no limit on who may sell them: without "Ignore User
	Permissions" a cashier kept to the shop's company sees the item at the till and is refused it."""
	have = frappe.db.get_value("Custom Field", {"dt": "Item", "fieldname": OWNER_FIELD}, ["name", "ignore_user_permissions"], as_dict=True)
	if have and have.ignore_user_permissions:
		run.ok("field Owning business on Item")
		return
	if have:
		run.change("field Owning business on Item: no longer hides another company's items from a login kept to one company")
		if run.apply:
			doc = frappe.get_doc("Custom Field", have.name)
			doc.ignore_user_permissions = 1
			doc.save()
		return
	run.change("field Owning business on Item (Link to Company)")
	if run.apply:
		from frappe.custom.doctype.custom_field.custom_field import create_custom_field

		create_custom_field(
			"Item",
			{
				"fieldname": OWNER_FIELD,
				"label": "Owning business",
				"fieldtype": "Link",
				"options": "Company",
				"insert_after": "item_group",
				"ignore_user_permissions": 1,
				"description": "The company that owns this item and supplies it to the shop (ADR-0011). Empty: the shop's own.",
			},
		)


def ensure_formats(frappe, run):
	for name, doctype, html in wanted_formats():
		row = frappe.db.get_value("Print Format", name, ["doc_type", "html", "disabled"], as_dict=True)
		if not row:
			run.change(f"print format {name} ({doctype})")
			if run.apply:
				frappe.get_doc(
					{
						"doctype": "Print Format",
						"name": name,
						"doc_type": doctype,
						"module": "Accounts",
						"standard": "No",
						"custom_format": 1,
						"print_format_type": "Jinja",
						"html": html,
						"disabled": 0,
					}
				).insert()
			continue
		if row.doc_type == doctype and same_html(row.html, html) and not row.disabled:
			run.ok(f"print format {name}")
			continue
		if row.doc_type != doctype:
			run.differ(f"print format {name}", f"it is for {row.doc_type}; left")
			continue
		if not run.replace:
			run.differ(f"print format {name}", "its design differs from this folder's copy (or it is disabled); left, --replace writes ours")
			continue
		run.change(f"print format {name}: this folder's design, enabled")
		if run.apply:
			doc = frappe.get_doc("Print Format", name)
			doc.html, doc.disabled, doc.custom_format, doc.print_format_type = html, 0, 1, "Jinja"
			doc.save()


def ensure_till(frappe, run, till, use):
	if not frappe.db.exists("POS Profile", till):
		raise SystemExit(f"FAILED: no till (POS Profile) {till}; nothing done")
	if use not in [format_name(t, "Sales Invoice") for t, _ in FORMATS] and not frappe.db.exists("Print Format", use):
		raise SystemExit(f"FAILED: no print format {use}; nothing done")
	have = frappe.db.get_value("POS Profile", till, "print_format")
	if have == use:
		run.ok(f"till {till}: prints {use}")
		return
	run.change(f"till {till}: prints {use} (was {have or 'ERPNext default'})")
	if run.apply:
		frappe.db.set_value("POS Profile", till, "print_format", use)


def parse(argv):
	site, apply, replace, till, use = None, False, False, None, None
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a == "--replace":
			replace = True
		elif a == "--till":
			till = next(it, "")
		elif a == "--use":
			use = next(it, "")
		elif a.startswith("--"):
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		elif site is None:
			site = a
		else:
			raise SystemExit(__doc__)
	if not site or bool(till) != bool(use):
		raise SystemExit(__doc__)
	return site, apply, replace, till, use


def main(argv):
	site, apply, replace, till, use = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply, replace)
	try:
		say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			ensure_owner_field(frappe, run)
			ensure_formats(frappe, run)
			if till:
				ensure_till(frappe, run, till, use)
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
