"""Loads made-up sample products into a STAGING or practice site, one or two for each product family.

For staff who test: each sample has everything a real product of its family should have (words, key
features, details, versions, a picture, a price and stock), so that they see in ERPNext, in the PIM and
at the shop how a well filled product looks. Every sample's name starts with "SAMPLE" and every Item
Code with "SAMPLE-".

Five words, each run by itself and each safe to run again:

        load   the Items with price and stock, and each product through the PIM: family, category, words,
               details, versions, picture, checked, approved and made ready for the shop
        send   one store plan for each sample, its category and the product itself onto the send list of
               one WooCommerce shop, which must be allowed to be sent to; the store app sends them
        words  only where an earlier load put a code such as "6_months" into a detail that is a plain text on
               this site: writes the words instead, and has the product checked, approved and made ready again
        state  what stands where, changes nothing
        retire the way back: every sample is stopped in the PIM (the store app then takes it off sale), its
               stock is written off, its bulk prices and its Items are switched off. Nothing is deleted,
               because orders that staff tried may name them; the backup is the only way to have none at all

Run from the bench's `sites` folder, as plain Python, after a backup:

        ../env/bin/python /path/to/load_samples.py load <site> --content samples.json --company "<name>" \\
            --warehouse "<name>" --prices "<price list>" --surface <PIM Sales Surface> --checkers <login>,<login> --apply
        ../env/bin/python /path/to/load_samples.py words <site> --content samples.json --checkers <login>,<login> --apply
        ../env/bin/python /path/to/load_samples.py send <site> --content samples.json --store <External Instance> \\
            --surface <PIM Sales Surface> --apply
        ../env/bin/python /path/to/load_samples.py state <site> --content samples.json --store <External Instance>

Without --apply, load does its work and takes it back, and send only says what it would send.
--checkers: the logins that check and approve in the PIM, one after the other (a PIM Reviewer, a PIM
Manager). The PIM lets nobody pass on what they sent themselves, and this program does not go round that.

--only a,b takes these families alone. --pieces is the stock of each Item (20). --cost-center where the
site asks for one.

It refuses a site unless its site_config.json holds "cetech_sample_products": 1, which a person sets on
a staging or practice site only. Nothing else in ERPNext, the PIM or the shop is changed: a family that
exists stays as it is, and a detail it does not ask for is left out and said.

The content file is not kept in this repository; README.md here gives its shape.
Exit codes: 0 finished; 1 refused; 2 finished with lines for a person.
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "erpnext", "companies"))
from business_companies import Run, say  # noqa: E402

WORDS = ("load", "words", "send", "state", "retire")
MARK, CODE = "SAMPLE ", "SAMPLE-"
ALLOWED = "cetech_sample_products"
GROUP = ("sample_products", "Sample products")
PROFILE = "PIM WooCommerce Publication Profile"
MAPPING = "PIM External Entity Mapping"
BRAND = "Sample brand"
COST_WITHOUT_PRICE = 20


def problems_of(content):
	"""What is wrong with the content file, before a site is touched."""
	found, families, items = [], set(), set()
	for product in content.get("products") or []:
		name = product.get("title") or "a product without a title"
		if not name.startswith(MARK):
			found.append(f"{name}: its title must start with {MARK.strip()}")
		if key_of(product) in families:
			found.append(f"{name}: its family is there twice; the second one needs a key")
		families.add(key_of(product))
		found += [f"{name}: {box} is empty" for box in ("family", "category", "google_category", "short", "long", "picture") if not product.get(box)]
		if not str(product.get("picture")).startswith("https://"):
			found.append(f"{name}: its picture must be an https address")
		versions = product.get("versions") or []
		if not versions:
			found.append(f"{name}: no versions")
		if len({json.dumps(version["values"], sort_keys=True) for version in versions}) < len(versions):
			found.append(f"{name}: two versions are the same")
		for version in versions:
			if not version["item"].startswith(CODE) or version["item"] in items:
				found.append(f"{name}: {version['item']} is there twice or does not start with {CODE}")
			items.add(version["item"])
			if not version.get("price", 0) > 0:
				found.append(f"{name}: {version['item']} has no price")
	for good in content.get("goods") or []:
		name = good.get("title") or good["item"]
		if not name.startswith(MARK) or not good["item"].startswith(CODE) or good["item"] in items:
			found.append(f"{name}: its title must start with {MARK.strip()} and its code with {CODE}, each only once")
		items.add(good["item"])
	return found or ([] if families else ["no products"])


def key_of(product):
	"""What names a sample: its family, or its own key where a family has a second one."""
	return product.get("key") or product["family"]


def parse(argv):
	opts = {f"--{key}": "" for key in ("content", "company", "warehouse", "prices", "surface", "store", "only", "cost-center", "checkers")}
	opts["--pieces"] = "20"
	apply, plain = False, []
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a in opts:
			opts[a] = next(it, "").strip()
		elif a.startswith("--"):
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		else:
			plain.append(a)
	needs = {"load": ("--company", "--warehouse", "--prices", "--surface", "--checkers"), "words": ("--checkers",), "send": ("--store", "--surface"), "state": (), "retire": ("--company", "--warehouse")}
	if len(plain) != 2 or plain[0] not in WORDS or not opts["--content"] or not all(opts[key] for key in needs[plain[0]]):
		raise SystemExit(__doc__)
	return plain[0], plain[1], apply, opts


def chosen(content, only):
	wanted = {family.strip() for family in only.split(",") if family.strip()}
	unknown = wanted - {key_of(product) for product in content["products"]}
	if unknown:
		raise SystemExit(f"REFUSED: not in the content file: {', '.join(sorted(unknown))}. Nothing done")
	return [product for product in content["products"] if not wanted or key_of(product) in wanted]


# ---------------------------------------------------------------- load


def base_records(frappe, run):
	if not frappe.db.exists("Brand", BRAND):
		run.change(f"brand {BRAND}")
		frappe.get_doc({"doctype": "Brand", "brand": BRAND}).insert()
	if not frappe.db.exists("Item Group", GROUP[1]):
		run.change(f"item group {GROUP[1]}")
		top = frappe.db.get_value("Item Group", {"parent_item_group": ("in", ("", None)), "is_group": 1})
		frappe.get_doc({"doctype": "Item Group", "item_group_name": GROUP[1], "parent_item_group": top}).insert()
	if not frappe.db.exists("PIM Category", GROUP[0]):
		run.change(f"category {GROUP[1]}")
		frappe.get_doc({"doctype": "PIM Category", "category_code": GROUP[0], "category_name": GROUP[1], "is_group": 1, "enabled": 1}).insert()


def category_of(frappe, product):
	code = f"sample_{product['family']}"
	if not frappe.db.exists("PIM Category", code):
		google = product["google_category"] if frappe.db.exists("PIM Google Category", product["google_category"]) else None
		frappe.get_doc(
			{
				"doctype": "PIM Category",
				"category_code": code,
				"category_name": product["category"],
				"parent_pim_category": GROUP[0],
				"google_category": google,
				"enabled": 1,
			}
		).insert()
	return code


def option_name(frappe, attribute, code):
	return frappe.db.get_value("PIM Attribute Option", {"attribute": attribute, "option_code": code}, "name")


def make_item(frappe, product, version, words, opts, pack=None):
	"""The ERPNext Item with its price and stock."""
	meta = frappe.get_meta("Item")
	defaults = {"company": opts["--company"], "default_warehouse": opts["--warehouse"]}
	if opts["--cost-center"]:
		defaults["selling_cost_center"] = opts["--cost-center"]
	doc = {
		"doctype": "Item",
		"item_code": version["item"],
		"item_name": f"{product['title']}{', ' + words if words else ''}"[:140],
		"item_group": GROUP[1],
		"stock_uom": "Nos",
		"is_stock_item": 1,
		"description": "Sample product for staff to test with. Not for sale.",
		"item_defaults": [defaults],
	}
	if pack:
		doc["uoms"] = [{"uom": "Nos", "conversion_factor": 1}, {"uom": pack["unit"], "conversion_factor": pack["pieces"]}]
	doc["barcodes"] = [
		{"barcode": code, "uom": unit}
		for code, unit in ((version.get("barcode"), "Nos"), ((pack or {}).get("barcode"), (pack or {}).get("unit")))
		if code
	]
	if version.get("serial"):
		doc |= {"has_serial_no": 1, "serial_no_series": version["serial"]}
	if meta.has_field("owning_company"):
		doc["owning_company"] = opts["--company"]
	frappe.get_doc(doc).insert()
	for price, unit in ((version.get("price"), "Nos"), ((pack or {}).get("price"), (pack or {}).get("unit"))):
		if price:
			frappe.get_doc(
				{"doctype": "Item Price", "item_code": version["item"], "price_list": opts["--prices"], "price_list_rate": price, "uom": unit}
			).insert()


def pieces_of(row, opts):
	return float(row.get("pieces", opts["--pieces"]))


def cost_of(row):
	return row.get("cost") or round((row.get("price") or COST_WITHOUT_PRICE) * 0.64, 2)


def make_good(frappe, good, opts):
	"""An Item that is no product in the PIM: for what staff try at the till, in the store and in buying."""
	pack = good.get("pack") or {}
	make_item(frappe, {"title": good["title"]}, good, "", opts, pack)
	if good.get("bulk"):
		first, last, price = good["bulk"]
		frappe.get_doc(
			{
				"doctype": "Pricing Rule",
				"title": f"{good['title']}, {first} to {last} pieces",
				"apply_on": "Item Code",
				"items": [{"item_code": good["item"]}],
				"price_or_product_discount": "Price",
				"selling": 1,
				"min_qty": first,
				"max_qty": last,
				"rate_or_discount": "Rate",
				"rate": price,
				"for_price_list": opts["--prices"],
				"currency": frappe.db.get_value("Price List", opts["--prices"], "currency"),
				"company": opts["--company"],
			}
		).insert()


def receive(frappe, items, opts):
	"""One receipt for the stock of all new samples, at its own made-up cost, or about two thirds of the price."""
	rows = [
		{
			"item_code": version["item"],
			"qty": pieces_of(version, opts),
			"t_warehouse": opts["--warehouse"],
			"basic_rate": cost_of(version),
			**({"cost_center": opts["--cost-center"]} if opts["--cost-center"] else {}),
		}
		for version in items
	]
	frappe.get_doc(
		{
			"doctype": "Stock Entry",
			"stock_entry_type": "Material Receipt",
			"company": opts["--company"],
			"remarks": "Stock of the sample products for staff who test",
			"items": rows,
		}
	).insert().submit()


def said(frappe, attribute, value):
	"""A version's value as a person reads it."""
	if isinstance(value, dict):
		short = frappe.db.get_value("UOM", value["uom"], "symbol") if frappe.get_meta("UOM").has_field("symbol") else None
		return f"{value['value']:g} {short or value['uom']}"
	return frappe.db.get_value("PIM Attribute Option", {"attribute": attribute, "option_code": value}, "option_label") or str(value)


def asked(frappe, family):
	return {
		row.attribute: row.variant_dimension
		for row in frappe.get_all(
			"PIM Family Attribute", filters={"parent": family, "parenttype": "PIM Product Family"}, fields=["attribute", "variant_dimension"]
		)
	}


def in_words(value, choices):
	"""What a plain text gets for a code of the PIM's list: its words. Anything else stays as it is."""
	if isinstance(value, list):
		return ", ".join(choices.get(one, one) for one in value) if choices else value
	return choices.get(value, value) if isinstance(value, str) else value


def text_choices(frappe):
	"""The details that the PIM's list gives choices for and that are a plain text on this site, with the words of each."""
	from cetech_pim.services import product_kinds

	texts = set(frappe.get_all("PIM Attribute", filters={"data_type": "Text"}, pluck="name"))
	return {code: dict(row["options"]) for code, row in product_kinds.details().items() if row.get("options") and code in texts}


def ensure_family(frappe, run, product):
	"""The product's family: the one that is there, or the PIM's ready-made kind of that code. What it asks for."""
	from cetech_pim.services import product_kinds

	family = product["family"]
	if not frappe.db.exists("PIM Product Family", family):
		made = product_kinds.add_kind(family)
		run.change(f"family {made['name']}")
		for row in made["left_out"]:
			run.differ(f"family {made['name']}", f"without {row['label']}: {row['reason']}")
	return asked(frappe, family)


def make_product(frappe, run, product, opts):
	"""One sample through the PIM's own functions. Returns its name, its new Items and what is left to do."""
	from cetech_pim.services import simple

	asks = ensure_family(frappe, run, product)
	texts = text_choices(frappe)
	details = {code: in_words(value, texts.get(code) or {}) for code, value in product["details"].items() if code in asks}
	left = [f"{code} is not asked by this family here" for code in product["details"] if code not in asks]
	versions = []
	for version in product["versions"]:
		said_as = {code: in_words(value, texts.get(code) or {}) for code, value in version["values"].items()}
		values = {code: value for code, value in said_as.items() if asks.get(code)}
		for code, value in said_as.items():
			if code in asks and not asks[code]:
				details.setdefault(code, value)
		versions.append({**version, "values": values})
	name = simple.add_product(product["title"], product["family"], different=1)["name"]
	simple.save(
		name,
		{
			"product": {"primary_category": category_of(frappe, product), "brand": BRAND, "no_manufacturer_model": 1},
			"text": {"short_description": product["short"], "long_description": product["long"], "features": product["features"]},
			"details": details,
		},
	)
	code = f"sample_{key_of(product)}"
	asset = frappe.get_doc(
		{
			"doctype": "PIM Media Asset",
			"asset_code": code,
			"asset_name": product["title"],
			"asset_kind": "Image",
			"source_type": "External URL",
			"external_url": product["picture"],
			"enabled": 1,
		}
	).insert()
	frappe.get_doc(
		{"doctype": "PIM Product Media", "product_model": name, "media_asset": asset.name, "media_role": "primary_image", "enabled": 1, "sort_order": 10}
	).insert()
	rows = []
	for version in versions:
		words = ", ".join(said(frappe, attribute, value) for attribute, value in version["values"].items())
		if not frappe.db.exists("Item", version["item"]):
			make_item(frappe, product, version, words, opts)
		values = {
			attribute: (option_name(frappe, attribute, value) or value) if isinstance(value, str) else value
			for attribute, value in version["values"].items()
		}
		rows.append({"values": values, "erp_item": version["item"], "label": words})
	failed = simple.add_versions(name, rows, "1 piece")["failed"]
	if failed:
		raise ValueError("; ".join(row["message"] for row in failed))
	simple.set_place(name, opts["--surface"], 1)
	needs = [row["text"] if isinstance(row, dict) else str(row) for row in simple.product(name)["left"]]
	if needs:
		return name, left + needs
	left += simple.send_for_check(name)["problems"]
	if product.get("waits"):
		return name, left  # It stays with whoever checks, for a person to find what is wrong with it.
	return name, left + approve(frappe, name, opts)


def approve(frappe, name, opts):
	"""Checked and approved by the logins of --checkers, then made ready for the shop. What is still to do."""
	from cetech_pim.services import simple

	left = []
	for person in opts["--checkers"].split(","):
		if frappe.db.get_value("PIM Product Model", name, "editorial_state") == "Approved":
			break
		frappe.set_user(person.strip())
		try:
			left += simple.pass_product(name)["problems"]
		finally:
			frappe.set_user("Administrator")
	return left + simple.make_ready_for_shops(name)["problems"]


def plain(frappe, words):
	from frappe.utils import strip_html

	return " ".join(strip_html(str(words)).split())


def model_of(frappe, product):
	return frappe.db.get_value("PIM Product Model", {"product_name": product["title"]}, "name")


def load(frappe, run, products, goods, opts):
	for doctype, key in (("Company", "--company"), ("Warehouse", "--warehouse"), ("Price List", "--prices"), ("PIM Sales Surface", "--surface")):
		if not frappe.db.exists(doctype, opts[key]):
			raise SystemExit(f"REFUSED: no {doctype} {opts[key]} here. Nothing done")
	for person in opts["--checkers"].split(","):
		if not frappe.db.get_value("User", person.strip(), "enabled"):
			raise SystemExit(f"REFUSED: no login {person.strip()} here. Nothing done")
	base_records(frappe, run)
	for number, product in enumerate(products):
		if name := model_of(frappe, product):
			run.ok(f"{product['title']}: product {name}")
			continue
		point = f"sample_{number}"
		frappe.db.savepoint(point)
		before = run.changes
		try:
			name, left = make_product(frappe, run, product, opts)
		except (frappe.ValidationError, frappe.PermissionError, ValueError, KeyError) as error:
			frappe.db.rollback(save_point=point)
			frappe.clear_messages()
			run.changes = before
			run.differ(product["title"], f"left out: {plain(frappe, error) or type(error).__name__}")
			continue
		if run.apply:
			frappe.db.commit()  # A run that breaks off goes on here when it is started again.
		run.change(f"{product['title']}: product {name}")
		if left:
			run.differ(product["title"], "; ".join(plain(frappe, words) for words in left))
	for good in goods:
		if frappe.db.exists("Item", good["item"]):
			run.ok(f"{good['item']} {good['title']}")
			continue
		frappe.db.savepoint("sample_good")
		try:
			make_good(frappe, good, opts)
		except frappe.ValidationError as error:
			frappe.db.rollback(save_point="sample_good")
			frappe.clear_messages()
			run.differ(f"{good['item']} {good['title']}", f"left out: {plain(frappe, error)}")
			continue
		run.change(f"{good['item']} {good['title']}")
	new = [
		version
		for product in products
		for version in product["versions"]
	] + [good for good in goods if pieces_of(good, opts)]
	new = [row for row in new if frappe.db.exists("Item", row["item"]) and not frappe.db.exists("Stock Ledger Entry", {"item_code": row["item"]})]
	if new and float(opts["--pieces"]) > 0:
		receive(frappe, new, opts)
		run.change(f"stock of {len(new)} Items into {opts['--warehouse']}")


def words(frappe, run, products, _goods, opts):
	from cetech_pim.services import simple

	texts = text_choices(frappe)
	for number, product in enumerate(products):
		name = model_of(frappe, product)
		held = frappe.get_all(
			"PIM Product Attribute Value",
			filters={"parent": name or "", "parenttype": "PIM Product Model", "attribute": ("in", list(texts) or [""])},
			fields=["attribute", "value_text"],
		)
		better = {}
		for row in held:
			value = product["details"].get(row.attribute)
			said_as = in_words(value, texts[row.attribute])
			# Only what an earlier load wrote: a text that a person changed since stays.
			if said_as != value and row.value_text in (value, ", ".join(value) if isinstance(value, list) else value):
				better[row.attribute] = said_as
		skus = {}
		by_item = {version["item"]: version["values"] for version in product["versions"]}
		for sku in frappe.get_all("PIM SKU", filters={"product_model": name or "", "item_code": ("in", list(by_item))}, pluck="name"):
			doc = frappe.get_doc("PIM SKU", sku)
			for row in doc.variant_values:
				code = by_item[doc.item_code].get(row.attribute)
				said_as = in_words(code, texts.get(row.attribute) or {})
				if said_as != code and row.value_text == code:
					row.value_text = said_as
					skus[sku] = doc
		if not better and not skus:
			run.ok(product["title"])
			continue
		frappe.db.savepoint(f"words_{number}")
		try:
			if frappe.db.get_value("PIM Product Model", name, "editorial_state") == "Approved":
				simple.make_changes(name)
			if better:
				simple.save(name, {"details": better})
			for doc in skus.values():
				doc.save()
			left = simple.send_for_check(name)["problems"]
			left += [] if product.get("waits") else approve(frappe, name, opts)
		except (frappe.ValidationError, frappe.PermissionError) as error:
			frappe.db.rollback(save_point=f"words_{number}")
			frappe.clear_messages()
			run.differ(product["title"], f"left as it was: {plain(frappe, error)}")
			continue
		if run.apply:
			frappe.db.commit()
		done = [f"{code} = {value}" for code, value in better.items()] + [f"{doc.item_code} = {doc.variant_label}" for doc in skus.values()]
		run.change(f"{product['title']}: {', '.join(done)}")
		if left:
			run.differ(product["title"], "; ".join(plain(frappe, one) for one in left))


# ---------------------------------------------------------------- send and state


def approved_listings(frappe, name, surface):
	return frappe.get_all(
		"PIM Listing",
		filters={"product_model": name, "sales_surface": surface, "editorial_state": "Approved", "enabled": 1},
		fields=["name", "locale"],
		order_by="creation",
	)


def send(frappe, run, products, _goods, opts):
	products = [product for product in products if not product.get("waits")]
	from cetech_commerce_bridge.woocommerce import publishing

	store = opts["--store"]
	allowed = frappe.db.get_value("Bridge Store Connection", {"external_instance": store}, "sending_allowed")
	mode = frappe.db.get_value("PIM External Instance", store, "outbound_mode")
	if not allowed or mode != "Live":
		raise SystemExit(f"REFUSED: {store} may not be sent to (Sending Allowed: {allowed}, Outbound Mode: {mode}). Nothing done")
	for product in products:
		label, name = product["title"], model_of(frappe, product)
		listings = approved_listings(frappe, name, opts["--surface"]) if name else []
		if not listings:
			run.differ(label, "not in the PIM yet, or not approved for this surface")
			continue
		if not run.apply:
			run.change(f"{label}: on the send list")
			continue
		try:
			profile = frappe.db.get_value(PROFILE, {"product_model": name, "external_instance": store}, "name")
			if not profile:
				profile = frappe.get_doc(
					{
						"doctype": PROFILE,
						"external_instance": store,
						"sales_surface": opts["--surface"],
						"product_model": name,
						"locale": listings[0].locale,
						"topology": "Variable" if len(product["versions"]) > 1 else "Simple",
						"participating_listings": [{"listing": row.name} for row in listings],
					}
				).insert().name
			waiting = publishing.send_missing_categories(profile)
			frappe.db.commit()
			if waiting.get("listed"):
				run.differ(label, "its category goes first; run send again in a few minutes")
				continue
			publishing.send_to_store(profile)
			frappe.db.commit()
			run.change(f"{label}: on the send list")
		except (frappe.ValidationError, frappe.PermissionError) as error:
			frappe.db.rollback()
			frappe.clear_messages()
			run.differ(label, plain(frappe, error))


def state(frappe, run, products, _goods, opts):
	products = [product for product in products if not product.get("waits")]
	for product in products:
		label, name = product["title"], model_of(frappe, product)
		if not name:
			run.differ(label, "not in the PIM")
			continue
		stage = frappe.db.get_value("PIM Product Model", name, "editorial_state")
		pieces = [
			f"{version['item']}: {sum(frappe.get_all('Bin', filters={'item_code': version['item']}, pluck='actual_qty')):g}"
			for version in product["versions"]
		]
		at_shop = ""
		if opts["--store"]:
			names = [name, *frappe.get_all("PIM Listing", filters={"product_model": name}, pluck="name")]
			at_shop = frappe.db.get_value(
				MAPPING, {"external_instance": opts["--store"], "internal_name": ("in", names), "external_entity_type": "product"}, "external_id"
			)
		line = f"{label}: {name}, {stage}, stock {', '.join(pieces)}" + (f", number {at_shop} at the shop" if at_shop else "")
		if stage != "Approved" or (opts["--store"] and not at_shop):
			run.differ(line, "not approved" if stage != "Approved" else "not at the shop yet")
		else:
			run.ok(line)


def retire(frappe, run, products, goods, opts):
	from cetech_pim.services.stop_selling import stop_selling

	items = [version["item"] for product in products for version in product["versions"]] + [good["item"] for good in goods]
	for product in products:
		name = model_of(frappe, product)
		if name and not frappe.db.get_value("PIM Product Model", name, "not_sold_online"):
			stop_selling(name, "The staff test is over")
			run.change(f"{product['title']}: stopped")
	left = frappe.get_all(
		"Bin", filters={"item_code": ("in", items), "warehouse": opts["--warehouse"], "actual_qty": (">", 0)}, fields=["item_code", "actual_qty"]
	)
	if left:
		rows = []
		for row in left:
			line = {"item_code": row.item_code, "qty": row.actual_qty, "s_warehouse": opts["--warehouse"]}
			serials = frappe.get_all("Serial No", filters={"item_code": row.item_code, "warehouse": opts["--warehouse"]}, pluck="name")
			if serials:
				line |= {"use_serial_batch_fields": 1, "serial_no": "\n".join(serials)}
			rows.append(line | ({"cost_center": opts["--cost-center"]} if opts["--cost-center"] else {}))
		frappe.get_doc(
			{"doctype": "Stock Entry", "stock_entry_type": "Material Issue", "company": opts["--company"], "remarks": "The staff test is over", "items": rows}
		).insert().submit()
		run.change(f"stock of {len(left)} Items written off")
	for rule in frappe.get_all("Pricing Rule Item Code", filters={"item_code": ("in", items), "parenttype": "Pricing Rule"}, pluck="parent", distinct=True):
		if not frappe.db.get_value("Pricing Rule", rule, "disable"):
			frappe.get_doc("Pricing Rule", rule).update({"disable": 1}).save()
			run.change(f"bulk price {rule}: switched off")
	for item in frappe.get_all("Item", filters={"name": ("in", items), "disabled": 0}, pluck="name"):
		frappe.get_doc("Item", item).update({"disabled": 1}).save()
		run.change(f"{item}: switched off")


def main(argv):
	word, site, apply, opts = parse(argv)
	with open(opts["--content"], encoding="utf-8") as handle:
		content = json.load(handle)
	if found := problems_of(content):
		raise SystemExit("REFUSED: " + "; ".join(found) + ". Nothing done")
	products = chosen(content, opts["--only"])
	goods = [] if opts["--only"] else content.get("goods") or []

	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	run = Run(apply)
	try:
		if not frappe.conf.get(ALLOWED):
			raise SystemExit(f"REFUSED: {site} does not hold {ALLOWED} in its site_config.json. Samples never go to production. Nothing done")
		frappe.set_user("Administrator")
		{"load": load, "words": words, "send": send, "state": state, "retire": retire}[word](frappe, run, products, goods, opts)
		if apply and word != "state":
			frappe.db.commit()
		else:
			frappe.db.rollback()
	except BaseException:
		frappe.db.rollback()
		raise
	finally:
		frappe.destroy()
	say(f"{run.changes} {'made' if apply else 'would be made'}, {run.right} right, {run.differs} for a person")
	return 2 if run.differs else 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
