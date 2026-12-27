"""Shop, quantity and wholesale prices from one plain sheet into ERPNext (the owner, 27 Dec 2026).

One line of the sheet is one price: which product, who buys, from how many pieces, the price of one.

        product,name,who_buys,from_how_many,price_for_one
        SAMPLE-CETECH-3,Sample: wall tiles,Everyone,1,95.00
        SAMPLE-CETECH-3,Sample: wall tiles,Everyone,10,90.00
        SAMPLE-CETECH-3,Sample: wall tiles,Wholesaler,1,68.00
        SAMPLE-CETECH-3,Sample: wall tiles,Wholesaler,50,64.00

"Everyone" is the shop's own price list (its prices hold the VAT); any other buyer is a Customer Group, whose
own price list takes the price (before VAT). From 1 piece it becomes an Item Price, from more a Pricing Rule
that names its price list and ends where the next one begins. The last one has no end: whoever buys more pays
that price too.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/price_sheet.py <site> sheet.csv --samples --back /private/back.json          # dry run
        ../env/bin/python /path/to/price_sheet.py <site> sheet.csv --samples --back /private/back.json --apply
        ../env/bin/python /path/to/price_sheet.py <site> --undo /private/back.json [--apply]

--samples: every product code begins with SAMPLE-, and the Items are made, in the Item Group Samples for Staff.
With --cost-center each of them gets that Selling Cost Center for the company, which the PIM asks of every Item
where Every Item Needs a Shop or Business Cost Centre is ticked: a shop, or the company's own where it has none.
With --percent the quantity prices become a discount in percent and not an amount. For a list in another
currency than the company's: ERPNext takes an amount only for an order in the list's own money, and gives the
full price at every quantity in any other. ERPNext is then asked in both.
Without --samples no code may begin so, and every product must exist: nothing is ever made for a real product but its
prices. A .csv or an .xlsx (its sheet named Prices) is read. One wrong line refuses the whole sheet.

Before anything is kept, ERPNext itself is asked for the price at every step, one piece below it and far above
the last. One answer that is not the sheet's, and nothing is kept.

Options: --company (CETECH Ghana), --price-list (the list for Everyone, Standard Selling (incl. VAT)),
--for-shop <file.json> (what `at_the_shop.php` puts on the shop's page), --tax (20: the percent it adds there
to prices before VAT). Exit codes: 0 finished; 1 refused or failed, nothing kept; 2 finished, with products
left out for a person.
"""

import csv
import json
import os
import sys
from decimal import Decimal, InvalidOperation

COLUMNS = ("product", "name", "who_buys", "from_how_many", "price_for_one")
# What staff may write at the top of a column of the workbook.
HEADINGS = {
	"product code": "product",
	"product name": "name",
	"who buys": "who_buys",
	"from how many": "from_how_many",
	"price for one": "price_for_one",
}
EVERYONE = "Everyone"
SAMPLE = "SAMPLE-"
SAMPLE_GROUP = "Samples for Staff"
SAMPLE_WORDS = "A sample for staff: copy how its prices are set. Never sell it, never count it, never publish it."
OURS = "Price sheet: "
OPTIONS = {
	"--company": "CETECH Ghana",
	"--price-list": "Standard Selling (incl. VAT)",
	"--tax": "20",
	"--back": "",
	"--undo": "",
	"--for-shop": "",
	"--cost-center": "",
}
RULE, PRICE, ITEM = "Pricing Rule", "Item Price", "Item"
PRICED_BY = ("rate_or_discount", "rate", "discount_percentage")


def say(text):
	print(text, flush=True)


class Refused(Exception):
	pass


# ---------------------------------------------------------------- the sheet


def number(text):
	"""A typed price or quantity: 1,250.50 and 1250.5 are one. None when it is not a number above 0."""
	try:
		value = Decimal(str(text).replace(",", "").replace(" ", ""))
	except InvalidOperation:
		return None
	return value if value.is_finite() and value > 0 else None


def heading(text):
	text = " ".join(str(text or "").replace("_", " ").split()).lower()
	return HEADINGS.get(text, text.replace(" ", "_"))


def read_rows(rows, samples):
	"""{product: {"name": ..., "buyers": {who: [(from, price), ...]}}} from the sheet's lines, or Refused."""
	products, problems = {}, []
	for line, row in enumerate(rows, 2):
		cells = {key: str(row.get(key) if row.get(key) is not None else "").strip() for key in COLUMNS}
		if not any(cells.values()):
			continue
		code, who = cells["product"], cells["who_buys"]
		start, price = number(cells["from_how_many"]), number(cells["price_for_one"])
		if not code or not who:
			problems.append(f"line {line}: the product code or who buys is missing")
		elif code.startswith(SAMPLE) != samples:
			problems.append(
				f"line {line}: {code} is not a sample" if samples else f"line {line}: {code} is a sample, not a product"
			)
		elif start is None or start != start.to_integral_value():
			problems.append(f"line {line}: {code}: From how many has to be a whole number, 1 or more")
		elif price is None or price != round(price, 2):
			problems.append(f"line {line}: {code}: the price has to be above 0, with at most two decimals")
		else:
			product = products.setdefault(code, {"name": cells["name"], "buyers": {}})
			product["name"] = product["name"] or cells["name"]
			who = EVERYONE if who.lower() == EVERYONE.lower() else who
			product["buyers"].setdefault(who, []).append((int(start), price))
	for code, product in products.items():
		if EVERYONE not in product["buyers"]:
			problems.append(f"{code}: no line for {EVERYONE}")
		for who, steps in product["buyers"].items():
			steps.sort()
			starts = [start for start, _price in steps]
			if starts[0] != 1:
				problems.append(f"{code}, {who}: the first line has to be from 1")
			if len(set(starts)) != len(starts):
				problems.append(f"{code}, {who}: two prices from the same quantity")
			elif any(later >= earlier for (_a, earlier), (_b, later) in zip(steps, steps[1:], strict=False)):
				problems.append(f"{code}, {who}: more pieces have to cost less for each one")
	if not products and not problems:
		problems.append("the sheet has no lines")
	if problems:
		raise Refused("; ".join(problems))
	return products


def read_sheet(path):
	if path.lower().endswith(".xlsx"):
		from openpyxl import load_workbook

		book = load_workbook(path, read_only=True, data_only=True)
		if "Prices" not in book.sheetnames:
			raise Refused("the workbook has no sheet named Prices")
		lines = [list(line) for line in book["Prices"].iter_rows(values_only=True)]
	else:
		with open(path, encoding="utf-8-sig", newline="") as handle:
			lines = list(csv.reader(handle))
	top = next((at for at, line in enumerate(lines) if "product" in [heading(cell) for cell in line]), None)
	names = [heading(cell) for cell in lines[top]] if top is not None else []
	if missing := [column for column in COLUMNS if column not in names]:
		raise Refused(f"the sheet has no column {', '.join(missing)}")
	return [dict(zip(names, line, strict=False)) for line in lines[top + 1 :]]


def rules_of(code, who, steps, percent=False):
	"""The Pricing Rules for the steps above one piece: {from: the rule's own fields}. A max_qty of 0 is no end.
	With percent, each says how much comes off the price of one, and holds in any currency."""
	above, first = steps[1:], steps[0][1]

	def off(price):
		if not percent:
			return {"rate_or_discount": "Rate", "rate": float(price), "discount_percentage": 0.0}
		return {"rate_or_discount": "Discount Percentage", "rate": 0.0, "discount_percentage": float(round((first - price) / first * 100, 6))}

	return {
		start: {
			"title": f"{OURS}{code}, {who}, from {start}"[:140],
			"min_qty": start,
			"max_qty": above[at + 1][0] - 1 if at + 1 < len(above) else 0,
			**off(price),
		}
		for at, (start, price) in enumerate(above)
	}


def questions(steps):
	"""[(how many, the price of one that ERPNext has to answer)]: each step, one below it, far above the last."""
	asked = {}
	for at, (start, price) in enumerate(steps):
		asked[start] = price
		if at and start - 1 not in asked:
			asked[start - 1] = steps[at - 1][1]
	asked[steps[-1][0] * 10 + 7] = steps[-1][1]
	return sorted(asked.items())


def for_the_shop(products, tax):
	"""What the shop's page needs: prices as a visitor pays them, so a group's prices with the VAT on top."""
	more = 1 + Decimal(str(tax)) / 100
	return [
		{
			"sku": code,
			"name": product["name"],
			"everyone": [[start, f"{price:.2f}"] for start, price in product["buyers"][EVERYONE]],
			"groups": {
				who: [[start, f"{price * more:.2f}"] for start, price in steps]
				for who, steps in product["buyers"].items()
				if who != EVERYONE
			},
		}
		for code, product in products.items()
	]


# ---------------------------------------------------------------- the site


class Run:
	def __init__(self, frappe, company, price_list, samples, cost_center="", percent=False):
		self.frappe, self.company, self.price_list, self.samples = frappe, company, price_list, samples
		self.cost_center, self.percent = cost_center, percent
		self.made, self.changed, self.left_out, self.right = [], [], [], 0

	def make(self, doctype, values):
		doc = self.frappe.get_doc({"doctype": doctype, **values}).insert()
		self.made.append([doctype, doc.name])
		return doc

	def change(self, doctype, name, values):
		doc = self.frappe.get_doc(doctype, name)
		before = {field: doc.get(field) for field in values}
		doc.update(values)
		doc.save()
		self.changed.append([doctype, name, before, values])


def lists_of(frappe, products, company, price_list):
	"""{who: (Customer Group or None, price list, currency)}, or Refused."""
	currency = frappe.get_cached_value("Company", company, "default_currency") if frappe.db.exists("Company", company) else None
	if not currency:
		raise Refused(f"there is no company {company} here")
	found, problems = {EVERYONE: (None, price_list)}, []
	for who in sorted({who for product in products.values() for who in product["buyers"]} - {EVERYONE}):
		group = frappe.db.get_value("Customer Group", who, ["name", "is_group", "default_price_list"], as_dict=True)
		if not group or group.name != who or group.is_group:
			problems.append(f"{who} is no Customer Group that a customer can be in")
		elif not group.default_price_list:
			problems.append(f"the Customer Group {who} has no Default Price List")
		else:
			found[who] = (who, group.default_price_list)
	names = [listed for _group, listed in found.values()]
	if len(set(names)) != len(names):
		problems.append("two of these buyers share one price list")
	for listed in sorted(set(names)):
		have = frappe.db.get_value("Price List", listed, ["currency", "selling", "enabled"], as_dict=True)
		if not have or not have.selling or not have.enabled:
			problems.append(f"there is no selling price list {listed} in use")
		elif len({frappe.db.get_value("Price List", other, "currency") for other in names}) > 1:
			problems.append(f"the price list {listed} is in {have.currency}, and not all of these lists are")
	if problems:
		raise Refused("; ".join(dict.fromkeys(problems)))
	return {who: (group, listed, frappe.db.get_value("Price List", listed, "currency")) for who, (group, listed) in found.items()}


def right_cost_center(frappe, name, company):
	have = frappe.db.get_value("Cost Center", name, ["name", "company", "is_group", "disabled"], as_dict=True)
	if not have or have.name != name or have.company != company or have.is_group or have.disabled:
		raise Refused(f"{name} is no cost centre of {company} that a sale can stand on")


def sample_group(run):
	frappe = run.frappe
	if not frappe.db.exists("Item Group", SAMPLE_GROUP):
		top = frappe.db.get_value("Item Group", {"parent_item_group": ("in", ("", None)), "is_group": 1})
		run.make("Item Group", {"item_group_name": SAMPLE_GROUP, "parent_item_group": top, "is_group": 0})


def item_of(run, code, name):
	"""The product's stock unit, once it is there and may be sold. Why not, in words, instead."""
	frappe = run.frappe
	fields = ["name", "disabled", "has_variants", "is_sales_item", "stock_uom", "item_group"]
	have = frappe.db.get_value(ITEM, code, fields, as_dict=True)
	if not have and run.samples:
		sample_group(run)
		values = {"item_code": code, "item_name": name or code, "item_group": SAMPLE_GROUP, "stock_uom": "Nos"}
		if run.cost_center:
			values["item_defaults"] = [{"company": run.company, "selling_cost_center": run.cost_center}]
		run.make(ITEM, {**values, "is_stock_item": 1, "description": SAMPLE_WORDS})
		return "Nos", None
	if not have or have.name != code:
		return None, "is not an Item here"
	if run.samples and have.item_group != SAMPLE_GROUP:
		return None, f"is there already, and not in the Item Group {SAMPLE_GROUP}"
	if have.disabled or have.has_variants or not have.is_sales_item:
		return None, "is switched off, not for sale, or a template with versions"
	return have.stock_uom, None


def rules_there(frappe, code):
	"""The selling Pricing Rules in use that name this Item."""
	parents = frappe.get_all("Pricing Rule Item Code", filters={"item_code": code, "parenttype": RULE}, pluck="parent")
	fields = ["name", "title", "disable", "min_qty", "max_qty", "for_price_list", "customer_group", *PRICED_BY]
	return frappe.get_all(RULE, filters={"name": ("in", parents or [""]), "selling": 1}, fields=fields)


def same_rule(have, rule):
	"""Whether a rule that is there says what the sheet says. The box of the other way of pricing doesn't count."""
	box = "rate" if rule["rate_or_discount"] == "Rate" else "discount_percentage"
	return (
		(have.min_qty, have.max_qty, have.rate_or_discount) == (rule["min_qty"], rule["max_qty"], rule["rate_or_discount"])
		and abs(have.get(box) - rule[box]) < 0.00001
	)


def one_product(run, code, product, lists):
	"""Puts one product's prices right. Why a person has to look first, in words; None when it is done."""
	frappe = run.frappe
	uom, why = item_of(run, code, product["name"])
	if why:
		return why
	there = rules_there(frappe, code)
	if others := [rule.name for rule in there if not rule.disable and not (rule.title or "").startswith(OURS)]:
		return f"has price rules of its own already: {', '.join(sorted(others))}. A person decides about them first"
	doubles = []
	rows = {}
	for who, (_group, listed, _currency) in lists.items():
		if who in product["buyers"]:
			rows[who] = frappe.get_all(
				PRICE,
				filters={"item_code": code, "price_list": listed, "selling": 1, "customer": ("in", ("", None))},
				fields=["name", "price_list_rate", "uom", "batch_no", "valid_from", "valid_upto"],
			)
			rows[who] = [row for row in rows[who] if (row.uom or uom) == uom and not row.batch_no]
			if len(rows[who]) > 1:
				doubles.append(listed)
	if doubles:
		return f"has more than one price in {', '.join(doubles)}. A person leaves one"
	for who, steps in product["buyers"].items():
		group, listed, currency = lists[who]
		first = float(steps[0][1])
		if not rows[who]:
			run.make(PRICE, {"item_code": code, "price_list": listed, "uom": uom, "price_list_rate": first})
			say(f"  + {code}: {first:.2f} {currency} in {listed}")
		elif abs(rows[who][0].price_list_rate - first) > 0.004:
			say(f"  ~ {code}: {rows[who][0].price_list_rate:.2f} becomes {first:.2f} {currency} in {listed}")
			run.change(PRICE, rows[who][0].name, {"price_list_rate": first})
		else:
			run.right += 1
		wanted = rules_of(code, who, steps, run.percent)
		ours = {rule.title: rule for rule in there if (rule.for_price_list, rule.customer_group or None) == (listed, group)}
		for start, rule in wanted.items():
			until = f"to {rule['max_qty']}" if rule["max_qty"] else "and more"
			have = ours.pop(rule["title"], None)
			price = f"{rule['discount_percentage']:.2f}% off" if run.percent else f"{rule['rate']:.2f} {currency}"
			if have and not have.disable and same_rule(have, rule):
				run.right += 1
			elif have:
				say(f"  ~ {code}: {who}, from {start} {until}: {price}")
				run.change(RULE, have.name, {"max_qty": rule["max_qty"], "disable": 0, **{field: rule[field] for field in PRICED_BY}})
			else:
				say(f"  + {code}: {who}, from {start} {until}: {price}")
				run.make(
					RULE,
					{
						**rule,
						"apply_on": "Item Code",
						"items": [{"item_code": code, "uom": uom}],
						"price_or_product_discount": "Price",
						"selling": 1,
						"applicable_for": "Customer Group" if group else "",
						"customer_group": group,
						"for_price_list": listed,
						"company": run.company,
						"currency": currency,
					},
				)
		for rule in ours.values():
			if not rule.disable:
				say(f"  - {code}: {who}, from {rule.min_qty:g}: not in the sheet any more, switched off")
				run.change(RULE, rule.name, {"disable": 1})
	return None


def rate_of(run, currency):
	"""What one of the list's money is in the company's, as a Sales Order written today takes it."""
	from erpnext.setup.utils import get_exchange_rate

	home = run.frappe.get_cached_value("Company", run.company, "default_currency")
	if currency == home:
		return 1
	rate = get_exchange_rate(currency, home, run.frappe.utils.nowdate(), "for_selling")
	if not rate:
		raise Refused(f"ERPNext has no exchange rate from {currency} to {home}, so no order can be written from this list")
	return rate


def asked_of_erpnext(run, code, who, how_many, lists, order_in=None):
	"""The price of one piece that ERPNext gives on a Sales Order for this many: in the list's own money, or
	with order_in on an order in the company's."""
	from erpnext.stock.get_item_details import get_item_details

	frappe = run.frappe
	group, listed, currency = lists[who]
	# Both the same: ERPNext puts the day's rate in place of the first by itself, and divides by it otherwise.
	rate = rate_of(run, currency)
	ctx = {
		"doctype": "Sales Order",
		"item_code": code,
		"company": run.company,
		"qty": how_many,
		"stock_qty": how_many,
		"customer_group": group or "Individual",
		"territory": "All Territories",
		"selling_price_list": listed,
		"price_list": listed,
		"currency": order_in or currency,
		"price_list_currency": currency,
		"conversion_rate": 1 if order_in else rate,
		"plc_conversion_rate": rate,
		"transaction_date": frappe.utils.nowdate(),
		"transaction_type": "selling",
	}
	out = get_item_details(frappe._dict(ctx))
	flt = frappe.utils.flt
	price = flt(out.get("price_list_rate"))
	# A percent rule comes back as both, the percent and the amount that it makes.
	off = flt(out.get("discount_amount")) or price * flt(out.get("discount_percentage")) / 100
	return round(price - off, 2)


def check_with_erpnext(run, products, lists):
	wrong, asked = [], 0
	home = run.frappe.get_cached_value("Company", run.company, "default_currency")
	abroad = lists[EVERYONE][2] != home
	if abroad and not run.percent:
		say(f"  ! An order in {home} gets the full price of this list at every quantity. --percent holds in both.")
	for code, product in products.items():
		for who, steps in product["buyers"].items():
			for how_many, price in questions(steps):
				if abroad and run.percent:
					answer, expected = asked_of_erpnext(run, code, who, how_many, lists, home), float(price) * rate_of(run, lists[who][2])
					asked += 1
					if abs(answer - expected) > 0.01:
						wrong.append(f"{code}, {who}, {how_many} pieces: ERPNext says {answer:.2f} {home}, the sheet {expected:.2f}")
				answer = asked_of_erpnext(run, code, who, how_many, lists)
				asked += 1
				if abs(answer - float(price)) > 0.004:
					wrong.append(f"{code}, {who}, {how_many} pieces: ERPNext says {answer:.2f}, the sheet {price:.2f}")
	return wrong, asked


def undo(frappe, back):
	"""Takes back what a run made or changed, where nobody has changed it since. Returns what was left."""
	left = []
	for doctype, name, before, after in reversed(back["changed"]):
		if not frappe.db.exists(doctype, name):
			left.append(f"{doctype} {name} is gone")
			continue
		doc = frappe.get_doc(doctype, name)
		if any(str(doc.get(field)) != str(value) and doc.get(field) != value for field, value in after.items()):
			left.append(f"{doctype} {name} was changed by somebody since")
			continue
		doc.update(before)
		doc.save()
		say(f"  ~ {doctype} {name}: as before")
	for doctype, name in reversed(back["made"]):
		if not frappe.db.exists(doctype, name):
			continue
		try:
			frappe.db.savepoint("one")
			frappe.delete_doc(doctype, name)
			say(f"  - {doctype} {name}")
		except frappe.LinkExistsError:
			frappe.db.rollback(save_point="one")
			left.append(f"{doctype} {name} is in use")
	return left


def parse(argv):
	options, words, on = dict(OPTIONS), [], set()
	rest = iter(argv)
	for word in rest:
		if word in ("--apply", "--samples", "--percent"):
			on.add(word)
		elif word in options:
			options[word] = next(rest, "").strip()
		elif word.startswith("--"):
			raise SystemExit(f"unknown option {word}\n{__doc__}")
		else:
			words.append(word)
	if len(words) != (1 if options["--undo"] else 2) or not (options["--undo"] or options["--back"]):
		raise SystemExit(__doc__)
	if options["--cost-center"] and "--samples" not in on:
		raise SystemExit("REFUSED: --cost-center is for --samples only. A real Item keeps its own defaults. Nothing done")
	if "--apply" in on and options["--back"] and os.path.exists(options["--back"]):
		raise SystemExit(f"REFUSED: {options['--back']} is there already, and it is an earlier run's way back. Nothing done")
	return words, options, on


def put_in(frappe, sheet, options, on):
	samples = "--samples" in on
	products = read_rows(read_sheet(sheet), samples)
	company, price_list = options["--company"], options["--price-list"]
	lists = lists_of(frappe, products, company, price_list)
	if options["--cost-center"]:
		right_cost_center(frappe, options["--cost-center"], company)
	run = Run(frappe, company, price_list, samples, options["--cost-center"], "--percent" in on)
	for code, product in list(products.items()):
		if why := one_product(run, code, product, lists):
			run.left_out.append(f"{code} {why}")
			del products[code]
	wrong, asked = check_with_erpnext(run, products, lists)
	if wrong:
		raise Refused("ERPNext does not give the sheet's prices: " + "; ".join(wrong))
	say(f"ERPNext was asked for {asked} prices and gave the sheet's each time.")
	for line in run.left_out:
		say(f"  ! left out: {line}")
	say(f"{len(products)} products; made {len(run.made)}, changed {len(run.changed)}, right already {run.right}, left out {len(run.left_out)}.")
	if options["--for-shop"]:
		currency = lists[EVERYONE][2]
		with open(options["--for-shop"], "w", encoding="utf-8") as handle:
			json.dump({"currency": currency, "products": for_the_shop(products, options["--tax"])}, handle, indent=1)
	return run


def main(argv):
	words, options, on = parse(argv)
	import frappe

	frappe.init(site=words[0])
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		if options["--undo"]:
			with open(options["--undo"], encoding="utf-8") as handle:
				left = undo(frappe, json.load(handle))
			for line in left:
				say(f"  ! left: {line}")
			back = None
		else:
			run = put_in(frappe, words[1], options, on)
			left, back = run.left_out, {"site": words[0], "made": run.made, "changed": run.changed}
		if "--apply" not in on:
			frappe.db.rollback()
			say("Dry run: nothing was kept. Run it again with --apply.")
			return 2 if left else 0
		if back:
			# The way back is on the disk before anything is kept.
			with open(options["--back"], "w", encoding="utf-8") as handle:
				json.dump(back, handle, indent=1, default=str)
		frappe.db.commit()
		say("Kept." + (f" The way back is in {options['--back']}." if back else ""))
		return 2 if left else 0
	except Refused as refusal:
		frappe.db.rollback()
		say(f"REFUSED: {refusal}. Nothing kept")
		return 1
	except Exception:
		frappe.db.rollback()
		raise
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
