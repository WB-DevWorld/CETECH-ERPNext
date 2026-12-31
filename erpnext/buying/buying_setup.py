"""What buying needs before the first purchase: re-order, places for goods that arrive, the market, units, the check.

The owner's description of the business (sections 2 and 3): a customer asks for goods we do not have, or
goods run low, and a Material Request says so; the buyer asks suppliers for prices, sends an order, or
goes to the market with cash; what arrives is received, checked and counted before it is sold; and the
same goods are bought by the carton and sold by the piece and the pack. ERPNext does all of this once it
is set up. Nothing set it up before this script (audit of 26 Dec 2026), and nothing had tried it:
`sites/journeys` now walks it.

Seven steps. Each can be run alone with --only, and each leaves what a person set differently:

  reorder     Stock Settings: "Raise Material Request when stock reaches re-order level" on. ERPNext then
              looks once a day, with its daily jobs, at every Item that has a re-order level, and raises
              one submitted Material Request per company for those at or under it. It counts what is on
              hand, plus what is already asked for and ordered, less what is promised to customers, so
              the same goods are not asked for twice. It asks in the Item's purchase unit, rounded up.
              The run says how many Items already carry a level, because each of them under its level
              gets a request the night after the switch goes on.
  levels      With --reorder-levels <list.csv>: re-order levels a person filled in, columns item_code,
              warehouse, reorder_level, reorder_qty. Each line adds the Item's re-order row for that
              warehouse with request type Purchase, or corrects its two numbers. The whole list is
              refused, with every fault named, when a line has an unknown Item or warehouse, a warehouse
              of a company not named, an Item that is switched off or not kept in stock, a number that
              is not one, or the same Item and warehouse twice. `reorder_levels.sample.csv` shows the
              shape with made-up codes; a real list stays out of this repository.
  warehouses  Two warehouses for each company named, beside its "Stores":
                "Goods Received, To Check"  goods wait here from the delivery until a person has
                                            counted and checked them, then a Stock Entry (Material
                                            Transfer) moves them to the shelf. Its Warehouse Type is
                                            "Receiving";
                "Damaged on Arrival"        a rejected warehouse, for what arrived broken or wrong.
              Neither is sold from: a till sells from the warehouse on its own profile, a WooCommerce
              shop counts only the warehouses chosen on its Store Connection, and a Medusa shop only the
              warehouse its stock location names.
              The Warehouse Type "Receiving" is made when the site has none of that name. ERPNext
              gives a type no rule of its own (it knows only Transit): the type is the sign by which
              another program can tell this warehouse from a shelf without reading its name, as the
              tick Is Rejected Warehouse tells it of the other. The store app refuses a warehouse of
              this type as a shop's shelf. A "Goods Received, To Check" that is there without a type
              gets it; one a person gave another type is listed and left.
  market      The Supplier Group "Market purchases" and the Supplier "Market purchase (cash)", with both
              ticks that allow a Purchase Invoice without a Purchase Order and without a Purchase
              Receipt. Where Buying Settings demand an order and a receipt first (step E3 of
              ../pim/setup_settings.py), a cash purchase at the market is still booked: one Purchase
              Invoice for this supplier with Update Stock ticked and paid from the cash account.
  units       The units Piece, Pack, Carton and Pallet, each a whole-number unit. ERPNext's own units
              (Nos, Unit, Box and the rest) are left as they are and never renamed. How many pieces are
              in a pack or a carton is said on each Item, in its table of units.
  check       The Quality Inspection Template "Goods received check": five plain readings, each answered
              Yes (in capitals or small letters; anything else rejects the goods). It is given to no
              Item by this step.
  inspect     With --inspect-item-groups "A,B": the Items of these groups (and the groups under them)
              that are bought and kept in stock get "Inspection Required before Purchase", and the
              template where they have none. A receipt of such an Item cannot be submitted without a
              submitted inspection. Which goods are inspected is the owner's decision, so nothing is
              ticked without this option.

The approval of large purchase orders is step E4 of ../pim/setup_settings.py, not here.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/buying_setup.py <site>                # dry run: reads only
        ../env/bin/python /path/to/buying_setup.py <site> --apply
        ... --companies "A,B" (default CETECH Ghana and Consolidated Businesses); --only "units,check";
        --reorder-levels <list.csv>; --inspect-item-groups "A,B"

Without --only it runs reorder, warehouses, market, units and check, and also levels and inspect when
their option is given. It never renames, moves or removes anything; a second run changes nothing. With
--apply it writes in one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused or
failed, nothing written; 2 finished with things listed for a person.
"""

import csv
import os
import sys
from decimal import Decimal, InvalidOperation

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "companies"))
from business_companies import Run, say  # noqa: E402

COMPANIES = ("CETECH Ghana", "Consolidated Businesses")
STEPS = ("reorder", "levels", "warehouses", "market", "units", "check", "inspect")
ALWAYS = ("reorder", "warehouses", "market", "units", "check")
LEVEL_COLUMNS = ("item_code", "warehouse", "reorder_level", "reorder_qty")
REQUEST_TYPE = "Purchase"

TO_CHECK = "Goods Received, To Check"
DAMAGED = "Damaged on Arrival"
# name -> whether it is a rejected warehouse
WAREHOUSES = {TO_CHECK: 0, DAMAGED: 1}
# The Warehouse Type of the place where goods wait to be checked. ERPNext knows no such type by itself.
RECEIVING = "Receiving"
RECEIVING_IS = "Goods that have arrived and wait to be counted and checked. Nothing is sold from a warehouse of this type."
# name -> the Warehouse Type it carries; a warehouse not named here is given none
TYPES = {TO_CHECK: RECEIVING}

MARKET_GROUP = "Market purchases"
MARKET_SUPPLIER = "Market purchase (cash)"
WITHOUT_ORDER_AND_RECEIPT = (
	"allow_purchase_invoice_creation_without_purchase_order",
	"allow_purchase_invoice_creation_without_purchase_receipt",
)

UNITS = ("Piece", "Pack", "Carton", "Pallet")

TEMPLATE = "Goods received check"
# A reading passes when it is answered Yes. ERPNext's plain comparison would reject "yes" and "YES", and
# with them the whole receipt, so each reading carries this rule instead.
PASSES = '(reading_value or "").strip().lower() == "yes"'
# reading -> what the person who checks looks at
READINGS = {
	"The right goods": "The goods are the ones that were ordered: the same product, size and colour.",
	"Quantity counted": "Every piece was counted, and the count is what the receipt says was accepted.",
	"Packaging whole": "No box, bag or seal is torn, crushed, wet or opened.",
	"Expiry date or batch readable": "The expiry date or the batch number can be read. Answer Yes when the goods carry neither.",
	"Label matches the order": "The name, the size and the barcode on the label are those of the order.",
}


# ---------------------------------------------------------------- decisions (no database)


def read_levels(rows):
	"""rows: dicts of the CSV. Returns {(item, warehouse): (level, quantity)}; refuses the whole list on any bad row."""
	out, problems = {}, []
	for number, row in enumerate(rows, 2):
		values = {name: (row.get(name) or "").strip() for name in LEVEL_COLUMNS}
		if not any(values.values()):
			continue
		item, warehouse = values["item_code"], values["warehouse"]
		try:
			level, quantity = Decimal(values["reorder_level"] or "0"), Decimal(values["reorder_qty"] or "0")
		except InvalidOperation:
			problems.append(f"line {number}: a level or a quantity is not a number")
			continue
		if not item or not warehouse:
			problems.append(f"line {number}: no item_code or no warehouse")
		elif (item, warehouse) in out:
			problems.append(f"line {number}: {item} at {warehouse} is listed twice")
		elif not (level.is_finite() and quantity.is_finite()) or level < 0 or quantity <= 0:
			problems.append(f"line {number}: {item} needs a level of 0 or more and a quantity above 0")
		else:
			out[(item, warehouse)] = (float(level), float(quantity))
	if problems or not out:
		raise SystemExit("REFUSED: " + ("; ".join(problems) or "the list has no lines") + ". Nothing done")
	return out


def levels_plan(wanted, items, warehouses, have, companies):
	"""What the list asks of the site. wanted: read_levels' answer; items: {code: its disabled, is_stock_item};
	warehouses: {name: its company, is_group, disabled}; have: {(item, warehouse): (level, quantity)} of the
	Purchase rows there. Returns (add, change, right, problems): keys to add, keys to correct, keys already
	right, and why the list is refused."""
	add, change, right, problems = [], [], [], []
	for key in wanted:
		item, warehouse = key
		found, place = items.get(item), warehouses.get(warehouse)
		if not found:
			problems.append(f"{item}: no such Item")
		elif found.get("disabled"):
			problems.append(f"{item}: the Item is switched off")
		elif not found.get("is_stock_item"):
			problems.append(f"{item}: the Item is not kept in stock")
		if not place:
			problems.append(f"{warehouse}: no such warehouse (for {item})")
		elif place.get("company") not in companies:
			problems.append(f"{warehouse}: belongs to {place.get('company')}, which was not named (for {item})")
		elif place.get("is_group") or place.get("disabled"):
			problems.append(f"{warehouse}: is a group or is switched off (for {item})")
	if problems:
		return [], [], [], list(dict.fromkeys(problems))
	for key, numbers in wanted.items():
		if key not in have:
			add.append(key)
		elif tuple(float(n or 0) for n in have[key]) != numbers:
			change.append(key)
		else:
			right.append(key)
	return add, change, right, []


def warehouse_problem(have, rejected, company):
	"""Why an existing warehouse of this name can't be used as is, or None."""
	if have["company"] != company:
		return f"belongs to {have['company']}"
	if have["is_group"]:
		return "is a group"
	if have["disabled"]:
		return "is switched off"
	if rejected and not have.get("is_rejected_warehouse"):
		return "is not marked as a rejected warehouse, so damaged goods in it could be picked for an order"
	if not rejected and have.get("is_rejected_warehouse"):
		return "is marked as a rejected warehouse, and goods that wait for the check are not rejected"
	return None


def type_plan(have, wanted):
	"""have: the Warehouse Type an existing warehouse carries, or nothing; wanted: the one this script gives it, or
	None. Returns (the type to set or None, why it is left or None). A type a person chose is never replaced."""
	have = (have or "").strip()
	if not wanted or have == wanted:
		return None, None
	if have:
		return None, f"has the Warehouse Type {have}, not {wanted}"
	return wanted, None


def unit_problem(have):
	"""Why an existing unit can't be used as is, or None."""
	if not have.get("enabled"):
		return "is switched off"
	if not have.get("must_be_whole_number"):
		return "may be sold in fractions (Must be Whole Number is not ticked)"
	return None


def supplier_plan(have):
	"""have: the market Supplier's group, disabled and its two ticks. Returns (ticks to set, why it is left)."""
	if have.get("disabled"):
		return [], "is switched off"
	if have.get("is_internal_supplier"):
		return [], "is an internal supplier"
	if have.get("supplier_group") != MARKET_GROUP:
		return [], f"is in the group {have.get('supplier_group') or 'none'}, not {MARKET_GROUP}"
	return [field for field in WITHOUT_ORDER_AND_RECEIPT if not have.get(field)], None


def template_rows():
	"""The readings as rows of the template: no number is asked for, and the rule above decides."""
	return [{"specification": reading, "numeric": 0, "formula_based_criteria": 1, "acceptance_formula": PASSES} for reading in READINGS]


def template_problem(rows):
	"""rows: [(reading, numeric, formula_based_criteria, acceptance_formula)] of the template on the site.
	Why it differs from ours, or None."""
	have = {name: (int(numeric or 0), int(by_rule or 0), (rule or "").strip()) for name, numeric, by_rule, rule in rows}
	want = dict.fromkeys(READINGS, (0, 1, PASSES))
	if have == want:
		return None
	missing = [name for name in want if name not in have]
	other = [name for name in have if name not in want]
	if missing or other:
		return "; ".join(
			part for part in (missing and f"without {', '.join(missing)}", other and f"with {', '.join(other)}") if part
		)
	return "a reading is not answered with a plain Yes"


def inspection_change(item):
	"""The fields to set on an Item of a group that is to be inspected: {} when it is right."""
	change = {}
	if not item.get("inspection_required_before_purchase"):
		change["inspection_required_before_purchase"] = 1
	if not item.get("quality_inspection_template"):
		change["quality_inspection_template"] = TEMPLATE
	return change


def names(text):
	return list(dict.fromkeys(part.strip() for part in text.split(",") if part.strip()))


def parse(argv):
	"""Returns (site, apply, companies, steps, the levels file or None, the item groups)."""
	opts = {"--companies": ",".join(COMPANIES), "--only": "", "--reorder-levels": "", "--inspect-item-groups": ""}
	site, apply = None, False
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a in opts:
			opts[a] = next(it, "").strip()
			if not opts[a]:
				raise SystemExit(f"{a} needs a value\n{__doc__}")
		elif a.startswith("--") or site is not None:
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		else:
			site = a
	if not site:
		raise SystemExit(__doc__)
	companies, groups = names(opts["--companies"]), names(opts["--inspect-item-groups"])
	if not companies:
		raise SystemExit("--companies names no company")
	steps = names(opts["--only"])
	unknown = [step for step in steps if step not in STEPS]
	if unknown:
		raise SystemExit(f"--only knows {', '.join(STEPS)}, not {', '.join(unknown)}")
	if not steps:
		steps = [*ALWAYS, *(["levels"] if opts["--reorder-levels"] else []), *(["inspect"] if groups else [])]
	if "levels" in steps and not opts["--reorder-levels"]:
		raise SystemExit("the step levels needs --reorder-levels <list.csv>")
	if "inspect" in steps and not groups:
		raise SystemExit('the step inspect needs --inspect-item-groups "A,B"')
	return site, apply, companies, [step for step in STEPS if step in steps], opts["--reorder-levels"] or None, groups


def read_levels_file(path):
	try:
		with open(path, encoding="utf-8-sig", newline="") as handle:
			reader = csv.DictReader(handle)
			missing = [name for name in LEVEL_COLUMNS if name not in (reader.fieldnames or [])]
			if missing:
				raise SystemExit(f"REFUSED: the list needs the columns {', '.join(LEVEL_COLUMNS)}; it has no {', '.join(missing)}. Nothing done")
			return read_levels(list(reader))
	except OSError as error:
		raise SystemExit(f"REFUSED: the list cannot be read ({error}). Nothing done") from None


# ---------------------------------------------------------------- steps on the site


def ensure_reorder(frappe, run):
	rows = frappe.db.count("Item Reorder", {"parenttype": "Item"})
	if frappe.db.get_single_value("Stock Settings", "auto_indent"):
		run.ok("Stock Settings: a Material Request is raised when stock reaches the re-order level")
	else:
		run.change(
			"Stock Settings: a Material Request is raised when stock reaches the re-order level "
			f"({rows} re-order levels are on Items now; each Item under its level gets a request the next night)"
		)
		if run.apply:
			doc = frappe.get_single("Stock Settings")
			doc.auto_indent = 1
			doc.save()
	job = frappe.db.get_value("Scheduled Job Type", {"method": "erpnext.stock.reorder_item.reorder_item"}, ["frequency", "stopped"], as_dict=True)
	if not job:
		say("note: ERPNext's daily re-order job is not listed on this site yet; it is after the next migrate")
	elif job.stopped:
		run.differ("ERPNext's daily re-order job", "is stopped (Scheduled Job Type); nothing is raised until it runs again; left")
	else:
		say(f"note: the re-order runs with ERPNext's {job.frequency.lower()} jobs, once a day, not at the moment of a sale")
	from frappe.utils.scheduler import is_scheduler_inactive

	if is_scheduler_inactive(verbose=False):
		say("note: this site's scheduler is switched off or paused, so nothing is raised until it runs")
	if frappe.db.get_single_value("Stock Settings", "reorder_email_notify"):
		say("note: an email goes to the Purchase Managers and Stock Managers for each request raised")
	else:
		say("note: no email is sent for a request raised; the buyer finds it in the list of Material Requests")


def ensure_levels(frappe, run, companies, wanted):
	codes = sorted({item for item, _warehouse in wanted})
	places = sorted({warehouse for _item, warehouse in wanted})
	items = {
		row.name: row
		for row in frappe.get_all("Item", filters={"name": ["in", codes]}, fields=["name", "disabled", "is_stock_item", "has_variants"])
	}
	warehouses = {
		row.name: row
		for row in frappe.get_all("Warehouse", filters={"name": ["in", places]}, fields=["name", "company", "is_group", "disabled"])
	}
	have = {
		(row.parent, row.warehouse): (row.warehouse_reorder_level, row.warehouse_reorder_qty)
		for row in frappe.get_all(
			"Item Reorder",
			filters={"parenttype": "Item", "parent": ["in", codes], "material_request_type": REQUEST_TYPE},
			fields=["parent", "warehouse", "warehouse_reorder_level", "warehouse_reorder_qty"],
		)
	}
	add, change, right, problems = levels_plan(wanted, items, warehouses, have, companies)
	if problems:
		raise SystemExit("REFUSED: the list of re-order levels has faults:\n  " + "\n  ".join(problems) + "\nNothing done")
	for item, warehouse in right:
		run.ok(f"re-order level of {item} at {warehouse}")
	for key in (*add, *change):
		item, warehouse = key
		level, quantity = wanted[key]
		text = f"re-order level of {item} at {warehouse}: at {level:g} or under, ask for {quantity:g}"
		if key in have:
			text += f" (was {have[key][0] or 0:g} and {have[key][1] or 0:g})"
		if items[item].has_variants:
			text += "; it has versions, and each version without levels of its own takes these"
		run.change(text)
	if not run.apply:
		return
	for item in dict.fromkeys(item for item, _warehouse in (*add, *change)):
		doc = frappe.get_doc("Item", item)
		for key in (*add, *change):
			if key[0] != item:
				continue
			level, quantity = wanted[key]
			row = next((r for r in doc.reorder_levels if r.warehouse == key[1] and r.material_request_type == REQUEST_TYPE), None)
			if not row:
				row = doc.append("reorder_levels", {"warehouse": key[1], "warehouse_group": key[1], "material_request_type": REQUEST_TYPE})
			row.warehouse_reorder_level, row.warehouse_reorder_qty = level, quantity
		save_item(doc)


def save_item(doc):
	doc.flags.ignore_permissions = True
	# Saving a template makes ERPNext copy its fields onto every variant; only what is named here is written.
	doc.flags.dont_update_variants = True
	doc.save()


def shelf_parent(frappe, company, abbr):
	"""The group the company's Stores warehouse sits in, else the company's top warehouse group."""
	stores = f"Stores - {abbr}"
	parent = frappe.db.get_value("Warehouse", stores, "parent_warehouse") if frappe.db.exists("Warehouse", stores) else None
	parent = parent or frappe.db.get_value("Warehouse", {"company": company, "is_group": 1}, "name", order_by="lft asc")
	if not parent:
		raise SystemExit(f"FAILED: {company} has no warehouse group to put the new warehouses in; nothing kept")
	return parent


def ensure_receiving_type(frappe, run):
	"""The Warehouse Type that tells the place where goods wait to be checked from a shelf."""
	if frappe.db.exists("Warehouse Type", RECEIVING):
		run.ok(f"warehouse type {RECEIVING}")
		return
	run.change(f"warehouse type {RECEIVING}, for goods that wait to be counted and checked")
	if run.apply:
		frappe.get_doc({"doctype": "Warehouse Type", "name": RECEIVING, "description": RECEIVING_IS}).insert()


def ensure_warehouses(frappe, run, company):
	abbr = frappe.get_cached_value("Company", company, "abbr")
	parent = None
	for name, rejected in WAREHOUSES.items():
		warehouse = f"{name} - {abbr}"
		fields = ["company", "is_group", "disabled", "is_rejected_warehouse", "warehouse_type"]
		have = frappe.db.get_value("Warehouse", warehouse, fields, as_dict=True)
		if have:
			problem = warehouse_problem(have, rejected, company)
			give, left = type_plan(have.get("warehouse_type"), TYPES.get(name))
			if problem or left:
				run.differ(f"warehouse {warehouse}", f"{problem or left}; left")
			elif give:
				run.change(f"warehouse {warehouse}: Warehouse Type {give}")
				if run.apply:
					doc = frappe.get_doc("Warehouse", warehouse)
					doc.warehouse_type = give
					doc.save()
			else:
				run.ok(f"warehouse {warehouse}")
			continue
		parent = parent or shelf_parent(frappe, company, abbr)
		kind = (", rejected warehouse" if rejected else "") + (f", Warehouse Type {TYPES[name]}" if name in TYPES else "")
		run.change(f"warehouse {warehouse} under {parent}{kind}")
		if run.apply:
			frappe.get_doc(
				{
					"doctype": "Warehouse",
					"warehouse_name": name,
					"company": company,
					"parent_warehouse": parent,
					"is_rejected_warehouse": rejected,
					"warehouse_type": TYPES.get(name),
					"is_group": 0,
				}
			).insert()


def ensure_market(frappe, run):
	if frappe.db.exists("Supplier Group", MARKET_GROUP):
		if frappe.db.get_value("Supplier Group", MARKET_GROUP, "is_group"):
			run.differ(f"supplier group {MARKET_GROUP}", "it is a group of groups; a supplier needs a plain one; left")
			return
		run.ok(f"supplier group {MARKET_GROUP}")
	else:
		parent = frappe.db.get_value("Supplier Group", {"is_group": 1}, "name", order_by="lft asc")
		run.change(f"supplier group {MARKET_GROUP}" + (f" under {parent}" if parent else ""))
		if run.apply:
			frappe.get_doc(
				{"doctype": "Supplier Group", "supplier_group_name": MARKET_GROUP, "parent_supplier_group": parent, "is_group": 0}
			).insert()
	fields = ["name", "supplier_group", "disabled", "is_internal_supplier", *WITHOUT_ORDER_AND_RECEIPT]
	have = frappe.db.get_value("Supplier", {"supplier_name": MARKET_SUPPLIER}, fields, as_dict=True)
	if not have:
		run.change(f"supplier {MARKET_SUPPLIER} in {MARKET_GROUP}, a Purchase Invoice allowed without Purchase Order and Receipt")
		if run.apply:
			frappe.get_doc(
				{
					"doctype": "Supplier",
					"supplier_name": MARKET_SUPPLIER,
					"supplier_type": "Individual",
					"supplier_group": MARKET_GROUP,
					**dict.fromkeys(WITHOUT_ORDER_AND_RECEIPT, 1),
				}
			).insert()
		return
	unticked, problem = supplier_plan(have)
	if problem:
		run.differ(f"supplier {MARKET_SUPPLIER}", f"{problem}; left")
	elif unticked:
		run.change(f"supplier {MARKET_SUPPLIER}: a Purchase Invoice allowed without Purchase Order and Receipt")
		if run.apply:
			doc = frappe.get_doc("Supplier", have.name)
			for field in unticked:
				doc.set(field, 1)
			doc.save()
	else:
		run.ok(f"supplier {MARKET_SUPPLIER}")


def ensure_units(frappe, run):
	for unit in UNITS:
		have = frappe.db.get_value("UOM", unit, ["enabled", "must_be_whole_number"], as_dict=True)
		if not have:
			run.change(f"unit {unit}, whole numbers only")
			if run.apply:
				frappe.get_doc({"doctype": "UOM", "uom_name": unit, "must_be_whole_number": 1, "enabled": 1}).insert()
			continue
		problem = unit_problem(have)
		if problem:
			run.differ(f"unit {unit}", f"{problem}; left")
		else:
			run.ok(f"unit {unit}")


def ensure_check(frappe, run):
	"""True when the template is there, or would be after this run."""
	if frappe.db.exists("Quality Inspection Template", TEMPLATE):
		rows = frappe.get_all(
			"Item Quality Inspection Parameter",
			filters={"parenttype": "Quality Inspection Template", "parent": TEMPLATE},
			fields=["specification", "numeric", "formula_based_criteria", "acceptance_formula"],
			order_by="idx",
		)
		problem = template_problem([tuple(row.values()) for row in rows])
		if problem:
			run.differ(f"quality inspection template {TEMPLATE}", f"{problem}; left")
		else:
			run.ok(f"quality inspection template {TEMPLATE}")
		return True
	run.change(f"quality inspection template {TEMPLATE}: {', '.join(READINGS)}; each answered Yes")
	if run.apply:
		for reading, description in READINGS.items():
			if not frappe.db.exists("Quality Inspection Parameter", reading):
				frappe.get_doc({"doctype": "Quality Inspection Parameter", "parameter": reading, "description": description}).insert()
		frappe.get_doc(
			{
				"doctype": "Quality Inspection Template",
				"quality_inspection_template_name": TEMPLATE,
				"item_quality_inspection_parameter": template_rows(),
			}
		).insert()
	return True


def ensure_inspection(frappe, run, groups, template_there):
	if not template_there:
		raise SystemExit(f"FAILED: no quality inspection template {TEMPLATE} on this site; run the step check first. Nothing kept")
	for group in groups:
		bounds = frappe.db.get_value("Item Group", group, ["lft", "rgt"])
		if not bounds:
			raise SystemExit(f"FAILED: no item group {group} on this site; nothing kept")
		inside = frappe.get_all("Item Group", filters={"lft": [">=", bounds[0]], "rgt": ["<=", bounds[1]]}, pluck="name")
		items = frappe.get_all(
			"Item",
			filters={"item_group": ["in", inside], "disabled": 0, "is_stock_item": 1, "is_purchase_item": 1, "has_variants": 0},
			fields=["name", "inspection_required_before_purchase", "quality_inspection_template"],
			order_by="name",
		)
		todo = {item.name: inspection_change(item) for item in items if inspection_change(item)}
		run.right += len(items) - len(todo)
		run.changes += len(todo)
		verb = "" if run.apply else "would be "
		say(f"item group {group}: {len(items)} Items bought and kept in stock; inspection before purchase {verb}switched on for {len(todo)}")
		if not run.apply:
			continue
		for name, change in todo.items():
			doc = frappe.get_doc("Item", name)
			doc.update(change)
			save_item(doc)


def run_all(frappe, run, companies, steps, wanted, groups):
	for company in companies:
		if not frappe.db.exists("Company", company):
			raise SystemExit(f"FAILED: no company {company} on this site; nothing done")
	if "reorder" in steps:
		ensure_reorder(frappe, run)
	if "levels" in steps:
		ensure_levels(frappe, run, companies, wanted)
	if "warehouses" in steps:
		ensure_receiving_type(frappe, run)
		for company in companies:
			ensure_warehouses(frappe, run, company)
	if "market" in steps:
		ensure_market(frappe, run)
	if "units" in steps:
		ensure_units(frappe, run)
	template_there = ensure_check(frappe, run) if "check" in steps else bool(frappe.db.exists("Quality Inspection Template", TEMPLATE))
	if "inspect" in steps:
		ensure_inspection(frappe, run, groups, template_there)
	elif "check" in steps:
		say('no Item is made to need an inspection (use --inspect-item-groups "A,B" for that)')


def main(argv):
	site, apply, companies, steps, levels_file, groups = parse(argv)
	wanted = read_levels_file(levels_file) if "levels" in steps else {}
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		say(f"site {site}, buying set-up of {', '.join(companies)}: {'APPLY' if apply else 'DRY RUN (reading only)'}; steps: {', '.join(steps)}")
		try:
			run_all(frappe, run, companies, steps, wanted, groups)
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
