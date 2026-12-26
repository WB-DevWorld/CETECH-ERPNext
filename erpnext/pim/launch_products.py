"""Loads chosen products from a content file into the PIM, as drafts, on Items that exist already.

Written for the 26 December 2026 launch: the words, facts and picture links of the candidate products
are prepared in one JSON file, and the ones the owner chooses are loaded in one run.

For each chosen Item code it makes what a person would make on the simple product page: the product
with its family, category, brand and details, its text, its pictures (as links, never copied), the
item, one offer of one stock unit, and, with --surface, a listing there. It first makes the families,
details, categories and brands the products need, where they are not there yet. Every record goes
through the PIM's own checks.

It approves nothing and sends nothing to a shop. It never changes an Item, a price or stock, and never
changes a product, family, category or detail that exists: an Item that already has a product is left
alone. With --send, each product that has everything the PIM asks for goes to "Ready for Review", for
a person to check and approve; one that still lacks something, or that the content file does not mark
"ready", stays a draft, and the run says why.

A product that comes in sizes or kinds has `versions` in the file: one line for each Item, with what
it differs by. Its own `item` is then only its name in the file (the ERPNext template). Either all its
versions are loaded or none.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/launch_products.py <site> --content products.json --only 10606,10648
        ../env/bin/python /path/to/launch_products.py <site> --content products.json --only 10606,10648 --surface <code> --send --apply

Without --apply it does all the work, says what it would make, and takes everything back.

--refresh changes products that are there already so that their words, key features and details follow
the file again, and makes nothing new. It leaves out, with the reason, a product that is approved, one
in sizes or kinds, and one a person has changed since it was loaded. Pictures, prices and the stage
stay as they are.

Options: --only all (every product of the file marked "ready"); --surface <PIM Sales Surface code>;
--prices "<price list>" (default Standard Selling), where each Item must have a price in its own unit.

The content file is not kept in this repository. Its shape is in erpnext/pim/README.md.
Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with lines for a person.
"""

import json
import os
import sys
from urllib.parse import urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "companies"))
from business_companies import Run, say  # noqa: E402

PRICES = "Standard Selling"
VALUE_FIELD = {
	"Text": "value_text",
	"Long Text": "value_long_text",
	"Integer": "value_integer",
	"Decimal": "value_decimal",
	"Boolean": "value_boolean",
	"URL": "value_url",
}
KINDS = (*VALUE_FIELD, "Select", "Measurement")
MAIN, OTHER = "primary_image", "alternate_image"
OPEN_STATES = ("Draft", "Enrichment", "Ready for Review")


# ---------------------------------------------------------------- decisions (no database)


def option_code(attribute, label, attributes):
	for code, text in attributes[attribute]["options"]:
		if label in (code, text):
			return code
	raise ValueError(f"{label!r} is not a choice of {attribute}")


def value_row(attribute, value, attributes):
	"""One typed value row of a product, from the content file's plain value."""
	kind = attributes[attribute]["type"]
	row = {"attribute": attribute}
	if kind == "Select":
		row["value_option"] = f"{attribute}-{option_code(attribute, value, attributes)}"
	elif kind == "Measurement":
		if value["unit"] not in attributes[attribute]["units"]:
			raise ValueError(f"{value['unit']!r} is not a unit of {attribute}")
		row.update(measurement_value=float(value["value"]), measurement_uom=value["unit"])
	else:
		row[VALUE_FIELD[kind]] = value
	return row


def versions(product):
	"""The Items a product is sold as: its versions, or the one Item it is."""
	return product.get("versions") or [{"item": product["item"], "values": {}}]


def version_problems(product, dimensions, attributes):
	"""What is wrong with a product's versions, in plain words."""
	problems, item, seen = [], product["item"], set()
	if dimensions and not product.get("versions"):
		return [f"{item}: {product['family']} differs by {', '.join(sorted(dimensions))}, and it has no versions"]
	if product.get("versions") and not dimensions:
		return [f"{item}: it has versions, and {product['family']} differs by nothing"]
	problems += [f"{item}: {a} belongs on its versions" for a in sorted(dimensions & set(product["details"]))]
	for version in product.get("versions") or []:
		if set(version["values"]) != dimensions:
			problems.append(f"{version['item']}: must say its {', '.join(sorted(dimensions))}, and nothing else")
			continue
		for attribute, value in version["values"].items():
			try:
				value_row(attribute, value, attributes)
			except (ValueError, KeyError, TypeError) as error:
				problems.append(f"{version['item']}: {error}")
		kind = json.dumps(version["values"], sort_keys=True)
		if kind in seen:
			problems.append(f"{version['item']}: another version of {item} is the same")
		seen.add(kind)
	return problems


def feature_problems(product):
	"""What is wrong with a product's key features. They may be left out: not every maker gives any."""
	features = product.get("key_features", [])
	if not isinstance(features, list) or not all(isinstance(line, str) and line.strip() for line in features):
		return [f"{product['item']}: key_features must be a list of lines, none of them empty"]
	if any("<" in line for line in features):
		return [f"{product['item']}: key_features must be plain words, without HTML"]
	if len({line.strip().lower() for line in features}) < len(features):
		return [f"{product['item']}: a key feature is there twice"]
	return []


def check_content(content):
	"""Problems of the content file, before a site is touched."""
	problems = []
	attributes = {a["code"]: a for a in content["attributes"]}
	families = {f["code"]: {row["attribute"] for row in f["attributes"]} for f in content["families"]}
	differ = {f["code"]: {row["attribute"] for row in f["attributes"] if row.get("variant")} for f in content["families"]}
	groups = {c["code"]: c["is_group"] for c in content["categories"]}
	problems += [f"detail {a['code']}: unknown type {a['type']}" for a in content["attributes"] if a["type"] not in KINDS]
	for code, rows in families.items():
		problems += [f"family {code}: no detail {row}" for row in sorted(rows - set(attributes))]
	seen = set()
	for product in content["products"]:
		item = product["item"]
		for code in {item, *(version["item"] for version in versions(product))}:
			if code in seen:
				problems.append(f"{code} is in the file twice")
			seen.add(code)
		if len({version["item"] for version in versions(product)}) < len(versions(product)):
			problems.append(f"{item}: one of its versions is in the file twice")
		for box in ("name", "title", "short_description", "long_description", "offer"):
			if not str(product.get(box) or "").strip():
				problems.append(f"{item}: {box} is empty")
		problems += feature_problems(product)
		if product["family"] not in families:
			problems.append(f"{item}: no family {product['family']}")
			continue
		problems += version_problems(product, differ[product["family"]], attributes)
		if groups.get(product["category"], 1):
			problems.append(f"{item}: category {product['category']} is a group or is not in the file")
		for attribute, value in product["details"].items():
			if attribute not in families[product["family"]]:
				problems.append(f"{item}: {attribute} is not a detail of {product['family']}")
				continue
			try:
				value_row(attribute, value, attributes)
			except (ValueError, KeyError, TypeError) as error:
				problems.append(f"{item}: {error}")
		for url in product["pictures"]:
			parts = urlsplit(url)
			if parts.scheme != "https" or not parts.netloc or not url.isascii() or " " in url:
				problems.append(f"{item}: picture address must be https, in plain characters: {url}")
	return problems


def choose(content, only):
	"""The products asked for, in the file's order. Refuses a code that is not in the file."""
	products = {p["item"]: p for p in content["products"]}
	if only == "all":
		return [p for p in content["products"] if p.get("verdict") == "ready"]
	wanted = [code.strip() for code in only.split(",") if code.strip()]
	unknown = [code for code in wanted if code not in products]
	if unknown or not wanted:
		raise SystemExit(f"REFUSED: not in the content file: {', '.join(unknown) or 'no codes given'}. Nothing done")
	return [p for p in content["products"] if p["item"] in set(wanted)]


def needed(content, products):
	"""The families, details and categories these products need; parents before children."""
	families = [f for f in content["families"] if f["code"] in {p["family"] for p in products}]
	names = {row["attribute"] for f in families for row in f["attributes"]}
	parents = {c["code"]: c["parent"] for c in content["categories"]}
	wanted = set()
	for product in products:
		code = product["category"]
		while code and code not in wanted:
			wanted.add(code)
			code = parents[code]
	ordered = []
	while len(ordered) < len(wanted):
		ordered += [
			c for c in content["categories"]
			if c["code"] in wanted and c not in ordered and (not c["parent"] or c["parent"] in {o["code"] for o in ordered})
		]
	return families, [a for a in content["attributes"] if a["code"] in names], ordered


def brands(products):
	"""The brand names these products carry, each once whatever its capitals."""
	names = {}
	for product in products:
		if product.get("brand"):
			names.setdefault(product["brand"].lower(), product["brand"])
	return list(names.values())


def parse(argv):
	opts = {"--content": "", "--only": "", "--surface": "", "--prices": PRICES}
	site, flags = None, {"--apply": False, "--send": False, "--refresh": False}
	it = iter(argv)
	for a in it:
		if a in flags:
			flags[a] = True
		elif a in opts:
			opts[a] = next(it, "").strip()
		elif a.startswith("--") or site is not None:
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		else:
			site = a
	if not site or not opts["--content"] or not opts["--only"] or not opts["--prices"]:
		raise SystemExit(__doc__)
	if flags["--refresh"] and (flags["--send"] or opts["--surface"]):
		raise SystemExit("--refresh changes words only: leave out --send and --surface")
	return site, flags["--apply"], flags["--send"], opts | {"--refresh": flags["--refresh"]}


# ---------------------------------------------------------------- on the site


def ensure(frappe, run, doctype, name, label, doc, same=()):
	"""Make a set-up record that is not there. One that is there stays as it is, and must fit."""
	if frappe.db.exists(doctype, name):
		have = frappe.db.get_value(doctype, name, [*same, "enabled"], as_dict=True)
		off = [f"{field} is {have[field]}, not {doc[field]}" for field in same if (have[field] or None) != (doc[field] or None)]
		if not have.enabled:
			off.append("it is switched off")
		if off:
			raise SystemExit(f"REFUSED: {label} is there already, but {'; '.join(off)}. Nothing kept")
		run.ok(label)
		return
	run.change(label)
	frappe.get_doc({"doctype": doctype, "enabled": 1, **doc}).insert()


def set_up(frappe, run, content, products):
	families, attributes, categories = needed(content, products)
	units = {unit for a in attributes for unit in a["units"]}
	missing = sorted(unit for unit in units if not frappe.db.exists("UOM", unit))
	if missing:
		raise SystemExit(f"REFUSED: no such unit on this site: {', '.join(missing)}. Nothing kept")
	group, group_name = content["attribute_group"]
	if attributes:
		ensure(frappe, run, "PIM Attribute Group", group, f"detail group {group_name}", {"group_code": group, "group_name": group_name})
	for a in attributes:
		ensure(
			frappe, run, "PIM Attribute", a["code"], f"detail {a['name']}",
			{
				"attribute_code": a["code"], "attribute_name": a["name"], "attribute_group": group,
				"data_type": a["type"], "allowed_units": [{"uom": unit} for unit in a["units"]],
			},
			same=("data_type",),
		)
		for order, (code, text) in enumerate(a["options"], 1):
			ensure(
				frappe, run, "PIM Attribute Option", f"{a['code']}-{code}", f"choice {a['name']}: {text}",
				{"attribute": a["code"], "option_code": code, "option_label": text, "sort_order": order * 10},
			)
	for f in families:
		rows = [
			{
				"attribute": row["attribute"], "required": row["required"], "sort_order": n * 10,
				"variant_dimension": int(bool(row.get("variant"))),
			}
			for n, row in enumerate(f["attributes"], 1)
		]
		if frappe.db.exists("PIM Product Family", f["code"]):
			have = {
				row.attribute: row.variant_dimension
				for row in frappe.get_all(
					"PIM Family Attribute",
					filters={"parent": f["code"], "parenttype": "PIM Product Family"},
					fields=["attribute", "variant_dimension"],
				)
			}
			lacks = sorted({row["attribute"] for row in rows} - set(have))
			if lacks:
				raise SystemExit(f"REFUSED: family {f['code']} is there already without: {', '.join(lacks)}. Nothing kept")
			other = sorted(row["attribute"] for row in rows if bool(have[row["attribute"]]) != bool(row["variant_dimension"]))
			if other:
				raise SystemExit(f"REFUSED: family {f['code']} is there already, and {', '.join(other)} tells its versions apart only in one of the two. Nothing kept")
		ensure(
			frappe, run, "PIM Product Family", f["code"], f"family {f['name']}",
			{"family_code": f["code"], "family_name": f["name"], "family_attributes": rows},
		)
	for c in categories:
		ensure(
			frappe, run, "PIM Category", c["code"], f"category {c['name']}",
			{"category_code": c["code"], "category_name": c["name"], "parent_pim_category": c["parent"], "is_group": c["is_group"]},
			same=("parent_pim_category", "is_group"),
		)
	for brand in brands(products):
		if frappe.db.exists("Brand", brand):
			run.ok(f"brand {brand}")
		else:
			run.change(f"brand {brand}")
			frappe.get_doc({"doctype": "Brand", "brand": brand}).insert()


def item_problem(frappe, item, prices):
	"""Why this Item cannot be sold as it is, or None. Also the notes a person should see."""
	have = frappe.db.get_value("Item", item, ["disabled", "has_variants", "stock_uom"], as_dict=True)
	if not have:
		return "is not an Item here", []
	if have.disabled or have.has_variants:
		return "is switched off or is a template", []
	notes = []
	units = frappe.get_all("Item Price", filters={"item_code": item, "price_list": prices, "price_list_rate": [">", 0]}, pluck="uom")
	if not units:
		notes.append(f"no price in {prices}")
	elif have.stock_uom not in units and None not in units and "" not in units:
		notes.append(f"priced per {', '.join(units)} but stocked per {have.stock_uom}: a shop gets no price")
	centres = frappe.get_all("Item Default", filters={"parent": item, "parenttype": "Item"}, pluck="selling_cost_center")
	if not any(centres):
		notes.append("no shop (Selling Cost Center) on the Item")
	from cetech_pim.api import item_owner

	if not item_owner(item):
		notes.append("no Owning business on the Item")
	return None, notes


def make_product(frappe, content, product, surface, send):
	"""One product with everything on it. Returns its PIM code and what it still lacks."""
	from cetech_pim.services import bulk_items
	from cetech_pim.services.locales import primary_locale
	from cetech_pim.services.readiness import evaluate_base_readiness

	attributes = {a["code"]: a for a in content["attributes"]}
	item = product["item"]
	# set_up has made it; the site's own spelling counts, as MariaDB ignores capitals.
	brand = frappe.db.get_value("Brand", product["brand"], "name") if product.get("brand") else None
	model = product.get("manufacturer_model")
	doc = frappe.get_doc(
		{
			"doctype": "PIM Product Model",
			"product_name": product["name"],
			"product_family": product["family"],
			"primary_category": product["category"],
			"brand": brand,
			"manufacturer_model": model or "",
			"attribute_values": [value_row(a, v, attributes) for a, v in product["details"].items()],
		}
	).insert()
	frappe.get_doc(
		{
			"doctype": "PIM Localized Content",
			"product_model": doc.name,
			"locale": primary_locale(),
			"title": product["title"],
			"short_description": product["short_description"],
			"long_description": product["long_description"],
			"benefits": [
				{"benefit_text": line.strip(), "sort_order": number * 10}
				for number, line in enumerate(product.get("key_features", []), 1)
			],
		}
	).insert()
	for number, url in enumerate(product["pictures"], 1):
		asset = frappe.get_doc(
			{
				"doctype": "PIM Media Asset",
				"asset_code": f"item_{frappe.scrub(item).replace('-', '_')}_{number}",
				"asset_name": f"{product['title'][:120]}, picture {number}",
				"asset_kind": "Image",
				"source_type": "External URL",
				"external_url": url,
				"enabled": 1,
			}
		).insert()
		frappe.get_doc(
			{
				"doctype": "PIM Product Media",
				"product_model": doc.name,
				"media_asset": asset.name,
				"media_role": MAIN if number == 1 else OTHER,
				"enabled": 1,
				"sort_order": number * 10,
			}
		).insert()
	for version in versions(product):
		sku = frappe.get_doc(
			{
				"doctype": "PIM SKU",
				"product_model": doc.name,
				"erp_item": version["item"],
				"variant_values": [value_row(a, v, attributes) for a, v in version["values"].items()],
				"enabled": 1,
			}
		).insert()
		frappe.get_doc(
			{"doctype": "PIM Sellable Offer", "display_label": product["offer"], "sku": sku.name, "quantity": 1, "enabled": 1}
		).insert()
	if surface:
		result = bulk_items.create_listings(doc.name, sales_surfaces=[surface])
		bad = [row["message"] for row in result["rows"] if not row["ok"]]
		if bad:
			raise ValueError("; ".join(bad))
	readiness = evaluate_base_readiness(doc.name)
	left = list(readiness.reasons)
	open_question = "" if product.get("verdict") == "ready" else product.get("note") or "the content file does not mark it ready"
	if open_question:
		left.append(f"an answer: {open_question}")
	if send and readiness.ready and not open_question:
		from cetech_pim.services.simple import send_for_check

		left += send_for_check(doc.name)["problems"]
	return doc.name, left


def same_details(rows, wanted):
	"""Whether a product's details say what the file says, in any order."""
	fields = ("attribute", "value_option", "measurement_value", "measurement_uom", *VALUE_FIELD.values())

	def plain(row):
		# An empty number box reads 0 on the site and is not in the file's row at all.
		values = (row.get(field) or "" for field in fields)
		return tuple(f"{value:g}" if isinstance(value, int | float) else str(value) for value in values)

	return sorted(plain(row) for row in rows) == sorted(plain(row) for row in wanted)


def refresh_product(frappe, content, product):
	"""Makes one loaded product follow the file again. Returns its PIM code and what was changed."""
	from cetech_pim.services import simple
	from cetech_pim.services.description_html import clean_long
	from cetech_pim.services.locales import primary_locale

	name = frappe.db.get_value("PIM SKU", {"erp_item": product["item"], "enabled": 1}, "product_model")
	if not name:
		raise ValueError("it is not in the PIM yet: load it first")
	if product.get("versions"):
		raise ValueError("it comes in sizes or kinds: change it in the PIM")
	doc = frappe.get_doc("PIM Product Model", name)
	text = frappe.get_doc("PIM Localized Content", {"product_model": name, "locale": primary_locale()})
	attributes = {a["code"]: a for a in content["attributes"]}
	rows = [value_row(a, v, attributes) for a, v in product["details"].items()]
	words = {box: product[box].strip() for box in ("title", "short_description", "long_description")}
	features = [line.strip() for line in product.get("key_features", [])]
	held = [row.benefit_text for row in sorted(text.benefits, key=lambda row: (row.sort_order or 0, row.idx))]

	off = [box for box, value in words.items() if (clean_long(text.get(box)) != clean_long(value) if box == "long_description" else (text.get(box) or "") != value)]
	if features and features != held:
		off.append("key_features")
	if not same_details(doc.attribute_values, rows):
		off.append("details")
	if doc.product_name != product["name"]:
		off.append("name")
	if not off:
		return name, []
	if doc.editorial_state not in OPEN_STATES:
		raise ValueError(f"its {', '.join(off)} differ, but it is {doc.editorial_state}: change it in the PIM")
	if {doc.modified_by, text.modified_by} != {"Administrator"}:
		raise ValueError(f"its {', '.join(off)} differ, but a person has changed it since it was loaded: change it in the PIM")

	waiting = doc.editorial_state == "Ready for Review"
	if waiting:
		# The PIM locks the words of a product that waits for its check, so it steps back and returns.
		simple.send_back(name, f"Brought in line with the content file: {', '.join(off)}.")
		doc.reload()
		text.reload()
	text.update(words)
	if "key_features" in off:
		text.set("benefits", [{"benefit_text": line, "sort_order": n * 10} for n, line in enumerate(features, 1)])
	text.save()
	doc.reload()
	doc.product_name = product["name"]
	if "details" in off:
		doc.set("attribute_values", rows)
	doc.save()
	if waiting:
		problems = simple.send_for_check(name)["problems"]
		if problems:
			raise ValueError("; ".join(problems))
	return name, off


def refresh(frappe, run, content, products):
	from frappe.utils import strip_html

	for number, product in enumerate(products):
		label = f"{product['item']} {product['title']}"
		point = f"refresh_product_{number}"
		frappe.db.savepoint(point)
		try:
			if product.get("verdict") != "ready":
				raise ValueError("the content file does not mark it ready")
			name, off = refresh_product(frappe, content, product)
		except (frappe.ValidationError, frappe.PermissionError, ValueError) as error:
			frappe.db.rollback(save_point=point)
			run.differ(label, f"left as it is: {' '.join(strip_html(str(error)).split())}")
			continue
		if off:
			run.change(f"{label}: product {name}, {', '.join(off)}")
		else:
			run.ok(f"{label}: product {name}")


def main(argv):
	site, apply, send, opts = parse(argv)
	with open(opts["--content"], encoding="utf-8") as handle:
		content = json.load(handle)
	problems = check_content(content)
	if problems:
		raise SystemExit("REFUSED: " + "; ".join(problems) + ". Nothing done")
	products = choose(content, opts["--only"])

	import frappe
	from frappe.utils import strip_html

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	run = Run(apply)
	try:
		frappe.set_user("Administrator")
		if opts["--refresh"]:
			refresh(frappe, run, content, products)
			products = []
		surface = opts["--surface"]
		if surface and not frappe.db.get_value("PIM Sales Surface", surface, "enabled"):
			raise SystemExit(f"REFUSED: no sales surface {surface} in use here. Nothing done")
		todo = []
		for product in products:
			codes = [version["item"] for version in versions(product)]
			on = {
				code: model
				for code in codes
				if (model := frappe.db.get_value("PIM SKU", {"erp_item": code, "enabled": 1}, "product_model"))
			}
			if len(on) == len(codes):
				run.ok(f"{product['item']}: already on product {', '.join(sorted(set(on.values())))}")
				continue
			if on:
				run.differ(product["item"], f"only {', '.join(on)} of its versions are in the PIM already; left out, add the rest there by hand")
				continue
			usable = True
			for code in codes:
				problem, notes = item_problem(frappe, code, opts["--prices"])
				for note in notes:
					run.differ(code, note)
				if problem:
					run.differ(code, f"{problem}; left out" + (f", and {product['item']} with it" if product.get("versions") else ""))
					usable = False
			if usable:
				todo.append(product)
		set_up(frappe, run, content, todo)
		for number, product in enumerate(todo):
			label = f"{product['item']} {product['title']}"
			point = f"launch_product_{number}"
			frappe.db.savepoint(point)
			try:
				name, left = make_product(frappe, content, product, surface, send)
			except (frappe.ValidationError, frappe.DuplicateEntryError, ValueError) as error:
				frappe.db.rollback(save_point=point)
				run.differ(label, f"left out: {' '.join(strip_html(str(error)).split())}")
				continue
			run.change(f"{label}: product {name}")
			if left:
				run.differ(label, "still needs: " + "; ".join(strip_html(reason) for reason in left))
		if apply:
			frappe.db.commit()
		else:
			frappe.db.rollback()
	except BaseException:
		frappe.db.rollback()
		raise
	finally:
		frappe.destroy()
	say(f"{run.changes} {'made' if apply else 'would be made (all taken back)'}, {run.right} right, {run.differs} for a person")
	return 2 if run.differs else 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
