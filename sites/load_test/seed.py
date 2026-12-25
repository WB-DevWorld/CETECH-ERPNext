"""Fill a TEST site for the load test: many products, twenty logins and the mark that says "test site".

Run from the bench's `sites` folder, never on a site anybody uses:

	LOAD_PASSWORD=... ../env/bin/python seed.py <site> --this-is-a-test-site [--products 10000]

Two products are made the way staff make them: one stays a draft and one goes through all three logins to
approved. The rest are copies of these two, written straight into the database, because 10,000 products by
way of the page would take hours. So the copies weigh what a real product weighs, and look alike.

Run it again with a larger number to add more. Refused: a site whose config does not have `allow_tests`, and
a site with a store that may send. Nothing is removed afterwards: throw the site away.
"""

import argparse
import json
import os
import struct
import sys
import zlib

import frappe

MARK = "CETECH LOAD TEST SITE"  # run.py looks for this note and its text
DRAFT, APPROVED = "Load test drill, draft", "Load test drill, approved"
KIND = "power_tools_cordless"
LOGINS = ("PIM Editor",) * 12 + ("PIM Reviewer",) * 4 + ("PIM Manager",) * 2 + ("Stock User",) * 2


def login_name(number):
	return f"load{number:02d}@example.com"


number = "lpad(n.i, 6, '0')"  # of a copy, in SQL


def by_role(role, nth=0):
	return login_name([i for i, each in enumerate(LOGINS, 1) if each == role][nth])


def refuse_unless_test_site():
	if not frappe.conf.get("allow_tests"):
		raise SystemExit("REFUSED: this site's config does not have allow_tests, so it is not a test site.")
	if frappe.db.count("PIM External Instance", {"outbound_mode": ["!=", "Disabled"]}):
		raise SystemExit("REFUSED: a store on this site is not Disabled.")


def make(doctype, key, **values):
	found = frappe.db.exists(doctype, key)
	return found or frappe.get_doc({"doctype": doctype, **values}).insert(ignore_permissions=True).name


def picture():
	"""A plain grey PNG of 1200 by 1200 pixels, without a picture library."""

	def chunk(kind, data):
		return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

	size = 1200
	return (
		b"\x89PNG\r\n\x1a\n"
		+ chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 0, 0, 0, 0))
		+ chunk(b"IDAT", zlib.compress((b"\0" + b"\xaa" * size) * size))
		+ chunk(b"IEND", b"")
	)


def logins(password):
	for number, role in enumerate(LOGINS, 1):
		email = login_name(number)
		if not frappe.db.exists("User", email):
			user = frappe.get_doc(
				{
					"doctype": "User",
					"email": email,
					"first_name": f"Load {number:02d}",
					"send_welcome_email": 0,
					"user_type": "System User",
					"roles": [{"role": role}],
				}
			)
			user.flags.no_welcome_mail = True
			user.insert(ignore_permissions=True)
		from frappe.utils.password import update_password

		update_password(email, password)


def setting():
	from cetech_pim.services import product_kinds

	if not frappe.db.exists("PIM Product Family", KIND):
		product_kinds.add_kind(KIND)
	make("PIM Category", "load_test", category_code="load_test", category_name="Load test", enabled=1)
	make(
		"PIM External System",
		"load_test",
		system_code="load_test",
		system_name="Load test",
		system_kind="Commerce",
		enabled=1,
	)
	make(
		"PIM External Instance",
		"load_test",
		instance_code="load_test",
		instance_name="Load test shop",
		external_system="load_test",
		environment="Staging",
		enabled=1,
	)
	make(
		"PIM Sales Surface",
		"load_test",
		surface_code="load_test",
		surface_name="Load test shop",
		external_instance="load_test",
		surface_kind="Ecommerce",
		enabled=1,
		transactional=1,
		allowed_audiences=[{"audience": "retail"}],
	)


def example(name, item):
	"""One product made as staff make it, up to and with "Where it is sold"."""
	from cetech_pim.services import media, simple

	found = frappe.db.get_value("PIM Product Model", {"product_name": name})
	if found:
		return found
	group = frappe.db.get_value("Item Group", {"is_group": 0})
	make("Item", item, item_code=item, item_name=name, item_group=group, stock_uom="Nos", is_stock_item=1)
	frappe.set_user(by_role("PIM Editor"))
	product = simple.add_product(name, KIND)["name"]
	photo = frappe.get_doc(
		{
			"doctype": "File",
			"file_name": f"{item}.png",
			"content": picture(),
			"is_private": 0,
			"attached_to_doctype": "PIM Product Model",
			"attached_to_name": product,
		}
	).insert()
	media.add_product_picture(product, photo.name)
	simple.save(
		product,
		json.dumps(
			{
				"product": {"primary_category": "load_test"},
				"text": {
					"short_html": "<p>A cordless drill for wood and metal, made up for the load test.</p>",
					"long_html": "<p>Use it with a 20 volt battery. In the box: drill and charger.</p>" * 6,
				},
				"details": {
					"battery_volts": "20",
					"cordless_platform": "Load test 20",
					"battery_included": frappe.get_all(
						"PIM Attribute Option", {"attribute": "battery_included"}, pluck="name", limit=1
					)[0],
					"in_the_box": "Drill\nCharger",
					"warranty": "1 year",
				},
			}
		),
	)
	simple.add_versions(product, json.dumps([{"values": {}, "erp_item": item}]))
	simple.set_place(product, "load_test", 1)
	frappe.db.commit()
	return product


def approve(product):
	from cetech_pim.services import simple

	if frappe.db.get_value("PIM Product Model", product, "editorial_state") == "Approved":
		return
	frappe.set_user(by_role("PIM Editor"))
	simple.send_for_check(product)
	for role in ("PIM Reviewer", "PIM Manager"):
		frappe.set_user(by_role(role))
		answer = simple.pass_product(product)
		if answer.get("problems"):
			raise SystemExit(f"FAILED: the example product was not approved: {answer['problems']}")
	frappe.db.commit()


def clone(doctype, source, name, over):
	"""One record again for each number in the table n, with other values where `over` has them (SQL)."""
	meta = frappe.get_meta(doctype)
	for field in meta.fields:
		if field.unique and field.fieldname not in over:
			over[field.fieldname] = f"concat('{field.fieldname[:4]}-', {number})"
	columns = [row[0] for row in frappe.db.sql(f"show columns from `tab{doctype}`")]
	values = [name if column == "name" else over.get(column, f"s.`{column}`") for column in columns]
	frappe.db.sql(
		f"insert ignore into `tab{doctype}` ({', '.join(f'`{column}`' for column in columns)})"
		f" select {', '.join(values)} from `tab{doctype}` s join n where s.name = %s",
		source,
	)


def copies(source, first, last, step, state):
	"""The product and all its records, for each number from first to last."""

	def ref(letter):
		return f"concat('LOAD-{letter}-', {number})"

	# As the PIM names its own: a product's name is its code, and a text's name begins with it.
	product = f"concat('PIM-PM-9', {number})"

	def children(parent, parenttype, new_parent):
		for table in frappe.get_meta(parenttype).get_table_fields():
			for row in frappe.get_all(
				table.options, {"parent": parent, "parenttype": parenttype}, pluck="name"
			):
				clone(table.options, row, f"concat('{row}-', n.i)", {"parent": new_parent})

	frappe.db.sql("create or replace temporary table n (i int primary key)")
	frappe.db.sql(f"insert into n select seq from seq_{first}_to_{last}_step_{step}")
	title = f"concat('Load product ', {number})"
	aged = "date_sub(now(), interval n.i minute)"
	clone(
		"PIM Product Model",
		source,
		product,
		{
			"product_name": title,
			"product_model_code": product,
			"editorial_state": state,
			"creation": aged,
			"modified": aged,
		},
	)
	children(source, "PIM Product Model", product)
	for row in frappe.get_all(
		"PIM Localized Content", {"product_model": source}, ["name", "locale"], limit=1
	):
		clone(
			"PIM Localized Content",
			row.name,
			f"concat({product}, '-{row.locale}')",
			{"product_model": product, "title": title, "slug": f"concat('load-', {number})"},
		)
	for row in frappe.get_all("PIM Product Media", {"product_model": source}, pluck="name", limit=1):
		clone("PIM Product Media", row, ref("M"), {"product_model": product})
	sku = frappe.get_all("PIM SKU", {"product_model": source}, ["name", "erp_item"], limit=1)[0]
	clone("Item", sku.erp_item, ref("I"), {"item_code": ref("I"), "item_name": title})
	children(sku.erp_item, "Item", ref("I"))
	clone(
		"PIM SKU", sku.name, ref("S"), {"product_model": product, "erp_item": ref("I"), "sku_code": ref("S")}
	)
	offer = frappe.get_all("PIM Sellable Offer", {"sku": sku.name}, pluck="name", limit=1)[0]
	of_product = (
		{"product_model": product} if frappe.get_meta("PIM Sellable Offer").has_field("product_model") else {}
	)
	clone("PIM Sellable Offer", offer, ref("O"), {"sku": ref("S"), "store_sku": ref("S"), **of_product})
	listing = frappe.get_all("PIM Listing", {"sellable_offer": offer}, pluck="name", limit=1)[0]
	of_product = (
		{"product_model": product} if frappe.get_meta("PIM Listing").has_field("product_model") else {}
	)
	clone(
		"PIM Listing",
		listing,
		ref("L"),
		{"sellable_offer": ref("O"), "store_sku": ref("S"), "editorial_state": state, **of_product},
	)


def main():
	parser = argparse.ArgumentParser(
		description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
	)
	parser.add_argument("site")
	parser.add_argument("--this-is-a-test-site", action="store_true")
	parser.add_argument("--products", type=int, default=10000)
	args = parser.parse_args()
	password = os.environ.get("LOAD_PASSWORD")
	if not args.this_is_a_test_site or not password:
		raise SystemExit(
			"REFUSED: give --this-is-a-test-site, and a password for the test logins in LOAD_PASSWORD."
		)
	frappe.init(args.site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		refuse_unless_test_site()
		if not frappe.db.count("Company"):
			raise SystemExit(
				"REFUSED: run ERPNext's set-up wizard on this site first (it needs a company and units)."
			)
		logins(password)
		setting()
		frappe.db.commit()
		draft, approved = example(DRAFT, "LOAD-ITEM-1"), example(APPROVED, "LOAD-ITEM-2")
		approve(approved)
		frappe.set_user("Administrator")
		# Of five products: two drafts, one waiting for a check, two approved.
		for offset, source, state in (
			(1, draft, "'Draft'"),
			(2, draft, "'Draft'"),
			(3, draft, "'Ready for Review'"),
			(4, approved, "'Approved'"),
			(5, approved, "'Approved'"),
		):
			copies(source, offset, args.products, 5, state)
			frappe.db.commit()
		for doctype in (
			"PIM Product Model",
			"PIM Localized Content",
			"PIM SKU",
			"PIM Listing",
			"PIM Sellable Offer",
			"PIM Product Media",
			"Item",
		):
			frappe.db.sql(f"analyze table `tab{doctype}`")
			print(f"{doctype}: {frappe.db.count(doctype)}")
		if not frappe.db.exists("Note", {"title": MARK}):
			frappe.get_doc(
				{"doctype": "Note", "title": MARK, "public": 1, "content": f"{MARK}: {args.site}"}
			).insert()
		frappe.db.commit()
		frappe.clear_cache()
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main())
