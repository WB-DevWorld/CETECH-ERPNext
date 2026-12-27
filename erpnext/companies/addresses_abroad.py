"""A parcel for another country carries the country and a phone number: ERPNext's own address templates.

What was seen (practice system, 27 Dec 2026, a web shop's order from a customer in the United States): the
Sales Order and the Delivery Note wrote the address as "1200 Sample Street, Apt 4, Oakland, CA 94601",
without the country and without the phone. The same order from the United Kingdom had both.

Why, read in ERPNext 16.60. How an address is written is an Address Template for each country. ERPNext
brings nine of its own (`erpnext/regional/address_template/templates`); every other country uses the
site's default one, which writes both. The one for the United States leaves the country out where the
country is the United States, as a company there wants it, and has no phone; those of seven countries in
Europe have no phone. Couriers ask for both on a parcel from abroad.

What it does: each Address Template of the site writes a made-up address. Where the country or the phone
is missing, and the text is still ERPNext's own, the missing part is added. A template that a person
changed is listed and left. Nothing else on the site is touched: orders and Delivery Notes keep the text
they were saved with, and the ones made afterwards have the new one.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/addresses_abroad.py <site>                 # dry run: reads only
        ../env/bin/python /path/to/addresses_abroad.py <site> --apply
        ../env/bin/python /path/to/addresses_abroad.py <site> --take-back --apply    # ERPNext's own text again

A second run changes nothing. An update of ERPNext does not write its templates again on a site that is set
up. Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with templates listed for a
person.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import Run, say  # noqa: E402

TEMPLATE = "Address Template"
PHONE = "+00 000 111 222"
SAMPLE = {
	"address_line1": "1 Sample Street",
	"address_line2": "Unit 2",
	"city": "Sampletown",
	"county": "",
	"state": "Sample State",
	"pincode": "10001",
	"phone": PHONE,
	"fax": "",
	"email_id": "",
}
# ERPNext's "leave the country out at home", for whichever country it names.
AT_HOME = re.compile(
	r"""\{%-?\s*if country != ["'][^"']*["']\s*-?%\}\s*(\{\{\s*country[^}]*\}\})\s*\{%-?\s*endif\s*-?%\}"""
)
WITH_PHONE = '{% if phone %}<br>{{ _("Phone") }}: {{ phone }}{% endif -%}\n'


# ---------------------------------------------------------------- decisions (no database)


def left_out(written, country):
	"""What an address, written by the template of its country, does not say."""
	low = written.lower()
	return [word for word, there in (("the country", country.lower() in low), ("the phone", PHONE in written)) if not there]


def completed(text, lacks):
	"""The template's text with what it leaves out."""
	if "the country" in lacks:
		text = AT_HOME.sub(r"\1", text)
	if "the phone" in lacks:
		text = text.rstrip() + "\n" + WITH_PHONE
	return text


def same(one, other):
	return "".join((one or "").split()) == "".join((other or "").split())


def parse(argv):
	flags = {arg for arg in argv if arg.startswith("--")}
	sites = [arg for arg in argv if not arg.startswith("--")]
	unknown = flags - {"--apply", "--take-back"}
	if len(sites) != 1 or unknown:
		raise SystemExit("usage: addresses_abroad.py <site> [--apply] [--take-back]")
	return sites[0], "--apply" in flags, "--take-back" in flags


# ---------------------------------------------------------------- the site


def written_by(frappe, text, country):
	return frappe.render_template(text, {**SAMPLE, "country": country}, restrict_globals=True)


def run_all(frappe, run, take_back):
	from erpnext.regional.address_template.setup import get_address_templates

	# ERPNext names them by its files, so "Bosnia And Herzegovina" there is "Bosnia and Herzegovina" here.
	erpnexts = {country.lower(): text for country, text in get_address_templates()}
	for row in frappe.get_all(TEMPLATE, fields=["name", "country", "template"], order_by="name asc"):
		called = f"{TEMPLATE} {row.name}"
		own = erpnexts.get(str(row.country).lower())
		if take_back:
			lacks = left_out(written_by(frappe, own, row.country), row.country) if own else []
			if lacks and same(row.template, completed(own, lacks)):
				run.change(f"{called}, ERPNext's own text again")
				frappe.db.set_value(TEMPLATE, row.name, "template", own)
			else:
				run.ok(called)
			continue
		lacks = left_out(written_by(frappe, row.template, row.country), row.country)
		if not lacks:
			run.ok(called)
			continue
		whole = completed(row.template, lacks)
		if not own or not same(row.template, own) or left_out(written_by(frappe, whole, row.country), row.country):
			run.differ(called, f"it leaves out {' and '.join(lacks)}, and it is not ERPNext's own text: a person adds it")
			continue
		run.change(f"{called}, with {' and '.join(lacks)}")
		frappe.db.set_value(TEMPLATE, row.name, "template", whole)


def main(argv):
	site, apply, take_back = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		say(f"site {site}, address templates: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			run_all(frappe, run, take_back)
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
