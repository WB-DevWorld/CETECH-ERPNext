"""The paper that goes with a parcel: the Print Format "Parcel paper" for Delivery Notes.

ERPNext's own designs of a Delivery Note print the address of whoever paid. Where a customer sends a parcel
to somebody else, neither that person's name nor their address stands on it, and nothing on it says which
delivery the customer chose or what they wrote beside it (the name of a bus station). "Parcel paper" prints:
who gets the goods, where, the phone number and whose it is, the delivery and the customer's own words from
the shop's order, the goods without prices, and lines to write the car and the driver on, or the signature.

It works for every Delivery Note. For one without a shop's order it prints what ERPNext knows.

Where the shop's order and the address on the Delivery Note differ, the paper says so and asks for a look:
staff may have changed the address after a call, or ERPNext took over an older address of that customer.

Run from the bench's `sites` folder, as plain Python (never with bench console). Copy this file,
parcel_paper.html and receipt_templates.py into the container together:

        ../env/bin/python /path/to/parcel_paper.py <site>              # dry run: reads only
        ../env/bin/python /path/to/parcel_paper.py <site> --apply
        ../env/bin/python /path/to/parcel_paper.py <site> --first --apply

--first also makes it the design that opens first when somebody prints a Delivery Note (a Property Setter,
default_print_format). Without it staff choose "Parcel paper" beside Print Format. The dry run names the
design that opens first today, which is the way back.

A "Parcel paper" that is there but differs from this folder's copy is listed and left; --replace writes this
folder's copy over it. No other design is touched. With --apply it writes in one go: if a step fails, nothing
is kept. Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with differences listed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from receipt_templates import Run, same_html, say  # noqa: E402

NAME = "Parcel paper"
DOCTYPE = "Delivery Note"
# ERPNext's module for Delivery Notes.
MODULE = "Stock"
FIRST = "default_print_format"


def design():
	with open(os.path.join(HERE, "parcel_paper.html"), encoding="utf-8") as f:
		return f.read()


def ensure_format(frappe, run):
	html = design()
	row = frappe.db.get_value("Print Format", NAME, ["doc_type", "html", "disabled"], as_dict=True)
	if not row:
		run.change(f"print format {NAME} ({DOCTYPE})")
		if run.apply:
			frappe.get_doc(
				{
					"doctype": "Print Format",
					"name": NAME,
					"doc_type": DOCTYPE,
					"module": MODULE,
					"standard": "No",
					"custom_format": 1,
					"print_format_type": "Jinja",
					"html": html,
					"disabled": 0,
				}
			).insert()
		return
	if row.doc_type != DOCTYPE:
		raise SystemExit(f"FAILED: a print format {NAME} is there already, for {row.doc_type}; nothing done")
	if same_html(row.html, html) and not row.disabled:
		run.ok(f"print format {NAME}")
		return
	if not run.replace:
		run.differ(f"print format {NAME}", "its design differs from this folder's copy (or it is disabled); left, --replace writes ours")
		return
	run.change(f"print format {NAME}: this folder's design, enabled")
	if run.apply:
		doc = frappe.get_doc("Print Format", NAME)
		doc.html, doc.disabled, doc.custom_format, doc.print_format_type = html, 0, 1, "Jinja"
		doc.save()


def ensure_first(frappe, run, first):
	have = frappe.get_meta(DOCTYPE).default_print_format or "Standard"
	if not first:
		say(f"opens first when a Delivery Note is printed: {have} (left)")
		return
	if have == NAME:
		run.ok(f"opens first when a Delivery Note is printed: {NAME}")
		return
	run.change(f"opens first when a Delivery Note is printed: {NAME} (was {have})")
	if run.apply:
		from frappe.custom.doctype.property_setter.property_setter import make_property_setter

		make_property_setter(DOCTYPE, None, FIRST, NAME, "Data", for_doctype=True)


def parse(argv):
	site, chosen = None, set()
	for a in argv:
		if a in ("--apply", "--replace", "--first"):
			chosen.add(a)
		elif a.startswith("--") or site is not None:
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		else:
			site = a
	if not site:
		raise SystemExit(__doc__)
	return site, "--apply" in chosen, "--replace" in chosen, "--first" in chosen


def main(argv):
	site, apply, replace, first = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply, replace)
	try:
		say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			ensure_format(frappe, run)
			ensure_first(frappe, run, first)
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
