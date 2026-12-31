"""The ready-made Role Profiles for staff: what each is for, which roles are in it, and what clashes.

The owner asked on 28 Dec 2026 for a library of Role Profiles, so that a member of staff is given one or
more of them instead of roles picked one by one. This file is that library. `staff_access.py` gives
profiles to people; this script never touches a person.

**A profile says what somebody may do, never for which company.** The company is a User Permission, which
`staff_access.py` sets beside the profile. A director of one company and the head of the group therefore
hold the same profile and differ by their companies.

  (nothing)           dry run: which profiles are missing or differ on this site
  --apply             makes the missing profiles and the one role of our own they need. A profile that
                      a person changed on the site is listed and left, unless --replace is given: a
                      change of a profile changes everybody who holds it
  --matrix FILE       what each profile may do with each kind of record, as a table (CSV). Read from the
                      rules of THIS site: a site may have rules of its own
  --gaps FILE         where the profiles are empty on this site (CSV). Once a site has one rule of its own for a kind
                      of record, ERPNext's standard rules for it count no more, and a standard role that the
                      site's rules leave out gives nothing there. A line is a difference and not yet a fault:
                      somebody may have taken the right away on purpose, so a person reads the list
  --conflicts         which profiles, pairs of profiles and logins let one person do two things that two
                      people should do. It names logins, so its output is private

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/role_profiles.py <site>
        ../env/bin/python /path/to/role_profiles.py <site> --apply

Changing a profile that people hold saves each of them again in the background: a worker has to run.
Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with things listed for a person.
"""

import csv
import itertools
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "companies"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import Run, say  # noqa: E402
from staff_audit import RIGHTS, letters  # noqa: E402

# Everybody with an employee record holds this one beside the others: ERPNext adds the role Employee when
# a login is linked to an employee, and takes it away again at the next save of a login that has Role
# Profiles without it (Frappe 16.60, `populate_role_profile_roles`).
EVERYBODY = "Employee Self-Service"
MANAGEMENT_VIEW = "CETECH Management View"

# name: (area, what the holder does, roles)
PROFILES = {
	EVERYBODY: ("Everybody", "Own employee record, own leave, own expenses", ("Employee",)),
	"Management View": ("Management", "Reads sales, buying, stock and the books. Changes nothing", (MANAGEMENT_VIEW, "Auditor")),
	"Shop Manager": (
		"Management",
		"Runs one shop: sales, its goods, the till, the web orders that need a decision",
		("Sales User", "Sales Manager", "Stock User", "CETECH POS Cashier"),
	),
	"Team Leader": ("Management", "Says yes or no to the leave and the expenses of their own people", ("Leave Approver", "Expense Approver")),
	"Finance Manager": ("Finance", "The books, taxes, limits, closing of a period", ("Accounts User", "Accounts Manager", "Auditor")),
	"Accountant": ("Finance", "Invoices, suppliers' bills, payments, bank and journal", ("Accounts User",)),
	"Price Keeper": ("Finance", "Selling prices and price lists, and who may go below the lowest price", ("Sales Master Manager", "Pricing Approver")),
	"Cashier": ("Sales", "Sells at the till and closes their own shift. Nothing else", ("CETECH POS Cashier",)),
	"Sales Executive": ("Sales", "Quotations, orders, customers, web orders", ("Sales User",)),
	"Sales Manager": ("Sales", "The same, and decides on payments and stopped orders", ("Sales User", "Sales Manager")),
	"Customer Support": ("Sales", "Answers customers' tickets and finds their orders", ("Agent", "Sales User")),
	"Storekeeper": ("Warehouse", "Receives, checks, moves, packs and hands over goods", ("Stock User", "Quality Manager")),
	"Warehouse Supervisor": (
		"Warehouse",
		"The same, and counts stock, corrects it and sends parcels with a courier",
		("Stock User", "Stock Manager", "Quality Manager"),
	),
	"Buyer": ("Buying", "Asks for prices, writes orders to suppliers", ("Purchase User",)),
	"Head of Buying": ("Buying", "The same, and approves orders and keeps suppliers", ("Purchase User", "Purchase Manager", "Purchase Master Manager")),
	"HR Officer": ("HR", "Employee records, leave, attendance. SEES PAY where pay is kept", ("HR User",)),
	"HR Manager": ("HR", "All of HR, and pay once it is used", ("HR User", "HR Manager")),
	"Product Editor": ("Products", "Adds products, writes their texts, adds pictures", ("PIM Editor",)),
	"Product Reviewer": ("Products", "Checks what editors send", ("PIM Reviewer",)),
	"Product Manager": ("Products", "Approves products, sets up kinds, sends to the shops", ("PIM Manager", "Item Manager")),
	"System Administrator": ("IT", "Logins, roles, settings. No business work under this login", ("System Manager",)),
}  # fmt: skip

# What the role for managers may read. Pay and people are not in it.
VIEW = (
	"Quotation", "Sales Order", "Delivery Note", "Sales Invoice", "POS Closing Entry", "Customer", "Item",
	"Item Price", "Price List", "Pricing Rule", "Supplier", "Material Request", "Request for Quotation",
	"Supplier Quotation", "Purchase Order", "Purchase Receipt", "Purchase Invoice", "Payment Entry", "Stock Entry",
	"Stock Reconciliation", "Stock Ledger Entry", "Bin", "Warehouse", "Company", "Cost Center",
)  # fmt: skip

# What one person can do, as ERPNext's rights say it: any one of the pairs is enough.
ABLE = {
	"give logins their rights": (("User", "write"), ("Role Profile", "write")),
	"change suppliers": (("Supplier", "write"), ("Supplier", "create")),
	"order goods": (("Purchase Order", "submit"),),
	"write orders to suppliers": (("Purchase Order", "create"),),
	"receive goods": (("Purchase Receipt", "submit"),),
	"hand out goods": (("Delivery Note", "submit"),),
	"correct the stock count": (("Stock Reconciliation", "submit"),),
	"book suppliers' bills": (("Purchase Invoice", "submit"),),
	"book payments": (("Payment Entry", "submit"),),
	"book by hand in the journal": (("Journal Entry", "submit"),),
	"close a till": (("POS Closing Entry", "submit"),),
	"sell": (("Sales Order", "submit"), ("Sales Invoice", "submit")),
	"set prices": (("Item Price", "write"),),
	"change employee records": (("Employee", "write"),),
	"book pay": (("Salary Slip", "submit"), ("Payroll Entry", "submit")),
	"write products": (("PIM Product Model", "create"),),
}

# (one thing, the other, how bad, why)
CLASHES = (
	("give logins their rights", "book payments", "high", "could give themselves any right and move money"),
	("give logins their rights", "book by hand in the journal", "high", "could give themselves any right and change the books"),
	("change suppliers", "book payments", "high", "could make a supplier and pay it"),
	("order goods", "book payments", "high", "could order and pay without a second person"),
	("order goods", "book suppliers' bills", "high", "could order and book the bill without a second person"),
	("receive goods", "book payments", "high", "could say goods came and pay for them"),
	("change employee records", "book pay", "high", "could make an employee and pay them"),
	("book pay", "book payments", "high", "could book pay and pay it out"),
	("close a till", "book by hand in the journal", "high", "could hide a missing amount"),
	("write orders to suppliers", "order goods", "medium", "can approve their own order: needs an approval step"),
	("order goods", "receive goods", "medium", "could order and say it came"),
	("hand out goods", "correct the stock count", "medium", "could hand out goods and write them off"),
	("set prices", "sell", "medium", "could lower a price and sell at it"),
)

# The kinds of record in the table --matrix writes, beside those of VIEW and ABLE.
MORE = (
	"Address", "Contact", "Account", "GL Entry", "Bank Account", "Landed Cost Voucher", "Quality Inspection", "Pick List",
	"Shipment", "POS Opening Entry", "POS Profile", "Employee", "Department", "Leave Application", "Leave Allocation",
	"Attendance", "Expense Claim", "Salary Structure Assignment", "User", "Role", "User Permission", "HD Ticket",
	"Bridge Store Order", "Bridge Store Connection", "Bridge Customer Request", "Bridge Company Settings", "PIM Settings",
)  # fmt: skip
# Roles Frappe gives every desk login by itself.
AUTOMATIC = ("All", "Desk User", "Guest")


# ---------------------------------------------------------------- decisions (no database)


def compare(wanted, have):
	"""(missing from the site's profile, more than wanted). `have` None: the profile is not there."""
	return sorted(set(wanted) - set(have or ())), sorted(set(have or ()) - set(wanted))


def rights_of(roles, rules):
	"""The rights a set of roles gives on every record of one kind (level 0, not only one's own)."""
	mine = set(roles) | set(AUTOMATIC)
	got = set()
	for rule in rules:
		if rule.get("role") in mine and not int(rule.get("permlevel") or 0) and not rule.get("if_owner"):
			got |= {right for right, _ in RIGHTS if rule.get(right)}
	return got


def able(roles, rules_of):
	"""What the holder of these roles can do, of ABLE. `rules_of(doctype)` gives the rules in force."""
	return {what for what, pairs in ABLE.items() if any(right in rights_of(roles, rules_of(kind)) for kind, right in pairs)}


def clashes(abilities):
	return [clash for clash in CLASHES if clash[0] in abilities and clash[1] in abilities]


def pairs_that_clash(rules_of, profiles=PROFILES):
	"""Pairs of profiles whose clash comes from holding both: [(one, other, clashes)]."""
	alone = {name: able(roles, rules_of) for name, (_, _, roles) in profiles.items()}
	found = []
	for one, other in itertools.combinations(profiles, 2):
		already = {c[:2] for name in (one, other) for c in clashes(alone[name])}
		new = [c for c in clashes(alone[one] | alone[other]) if c[:2] not in already]
		if new:
			found.append((one, other, new))
	return found


def gaps(standard, own, roles):
	"""What ERPNext's standard rules give these roles and the site's own do not:
	[(role, level, own records only, standard, here, missing)], the rights as letters."""

	def by_role(rules):
		got = {}
		for rule in rules:
			if rule.get("role") in roles:
				key = (rule["role"], int(rule.get("permlevel") or 0), int(rule.get("if_owner") or 0))
				got.setdefault(key, set()).update(sign for right, sign in RIGHTS if rule.get(right))
		return got

	def written(signs):
		return "".join(sign for _, sign in RIGHTS if sign in signs)

	want, have = by_role(standard), by_role(own)
	return [(*key, written(want[key]), written(have.get(key, ())), written(want[key] - have.get(key, set()))) for key in sorted(want) if want[key] - have.get(key, set())]


# ---------------------------------------------------------------- the site


def reader(frappe):
	kept = {}

	def rules_of(doctype):
		if doctype not in kept:
			there = frappe.db.exists("DocType", doctype)
			kept[doctype] = [p.as_dict() for p in frappe.get_meta(doctype).permissions] if there else []
		return kept[doctype]

	return rules_of


def make_view_role(frappe, run):
	from frappe.permissions import add_permission

	if run.apply and not frappe.db.exists("Role", MANAGEMENT_VIEW):
		frappe.get_doc({"doctype": "Role", "role_name": MANAGEMENT_VIEW, "desk_access": 1}).insert()
	for kind in VIEW:
		if not frappe.db.exists("DocType", kind):
			continue
		mine = [p for p in frappe.get_meta(kind).permissions if p.role == MANAGEMENT_VIEW]
		if mine and letters(mine[0]).replace("S", "") == "rRp":
			run.right += 1
			continue
		if mine:
			run.differs += 1
			say(f"  differs   {MANAGEMENT_VIEW} on {kind}: {letters(mine[0])}; a person changed it, left")
			continue
		run.changes += 1
		if run.apply:
			name = add_permission(kind, MANAGEMENT_VIEW, 0)
			rule = frappe.get_doc("Custom DocPerm", name or {"parent": kind, "role": MANAGEMENT_VIEW, "permlevel": 0})
			# Frappe ticks Export and more on a new rule by itself (read_addresses.py).
			rule.update({right: int(right in ("read", "report", "print")) for right, _ in RIGHTS if rule.meta.has_field(right)})
			rule.save()
	say(f"  role {MANAGEMENT_VIEW}: reading, reports and print on {len(VIEW)} kinds of record")


def make_profiles(frappe, run, replace):
	there = set(frappe.get_all("Role", filters={"disabled": 0}, pluck="name")) | {MANAGEMENT_VIEW}
	for name, (_, _, roles) in PROFILES.items():
		lacking = [role for role in roles if role not in there]
		if lacking:
			run.differs += 1
			say(f"  left      {name}: the site has no role {', '.join(lacking)}")
			continue
		exists = frappe.db.exists("Role Profile", name)
		doc = frappe.get_doc("Role Profile", name) if exists else frappe.new_doc("Role Profile")
		missing, more = compare(roles, [r.role for r in doc.roles]) if exists else (list(roles), [])
		if exists and not missing and not more:
			run.right += 1
			continue
		if exists and not replace:
			run.differs += 1
			say(f"  differs   {name}: lacks {', '.join(missing) or 'nothing'}; has more: {', '.join(more) or 'nothing'}. Left")
			continue
		run.changes += 1
		say(f"  {'change' if exists else 'make'}      {name}: {', '.join(roles)}")
		if run.apply:
			doc.update({"role_profile": name, "roles": [{"role": role} for role in roles]})
			doc.save()


def matrix(frappe, path):
	rules_of = reader(frappe)
	kinds = [k for k in dict.fromkeys((*VIEW, *(k for pairs in ABLE.values() for k, _ in pairs), *MORE)) if rules_of(k)]
	with open(path, "w", encoding="utf-8", newline="") as f:
		out = csv.writer(f)
		out.writerow(["Record", *PROFILES])
		for kind in kinds:
			out.writerow([kind, *(letters(dict.fromkeys(rights_of(roles, rules_of(kind)), 1)) for _, _, roles in PROFILES.values())])
		for what, doctype in (("page", "Page"), ("report", "Report")):
			allowed = {}
			for row in frappe.get_all("Has Role", filters={"parenttype": doctype}, fields=["parent", "role"]):
				allowed.setdefault(row.parent, set()).add(row.role)
			custom = {c.name: c.get(what) for c in frappe.get_all("Custom Role", fields=["name", "page", "report"]) if c.get(what)}
			own = {}
			for row in frappe.get_all("Has Role", filters={"parenttype": "Custom Role"}, fields=["parent", "role"]):
				if row.parent in custom:
					own.setdefault(custom[row.parent], set()).add(row.role)
			allowed.update(own)
			numbers = [len([1 for those in allowed.values() if those & {*roles, *AUTOMATIC}]) for _, _, roles in PROFILES.values()]
			out.writerow([f"({what}s that open)", *numbers])
	say(f"Table written: {path} ({len(kinds)} kinds of record). " + " ".join(f"{sign}={right}" for right, sign in RIGHTS))


def write_gaps(frappe, path):
	holders = {}
	for name, (_, _, roles) in PROFILES.items():
		for role in roles:
			holders.setdefault(role, []).append(name)
	own = {}
	for rule in frappe.get_all("Custom DocPerm", fields=["*"], limit=0):
		own.setdefault(rule.parent, []).append(rule)
	lines = 0
	with open(path, "w", encoding="utf-8", newline="") as f:
		out = csv.writer(f)
		out.writerow(["record", "role", "level", "own records only", "standard", "here", "missing", "profiles", "roles with a rule here"])
		for kind in sorted(own):
			standard = frappe.get_all("DocPerm", filters={"parent": kind}, fields=["*"], limit=0)
			named = ", ".join(sorted({rule.role for rule in own[kind]}))
			for role, level, mine, want, here, missing in gaps(standard, own[kind], set(holders)):
				lines += 1
				out.writerow([kind, role, level, "yes" if mine else "", want, here, missing, "; ".join(holders[role]), named])
	say(f"Table written: {path} ({lines} differences; {len(own)} kinds of record have rules of the site's own)")


def show_conflicts(frappe):
	rules_of = reader(frappe)
	say("\nOne profile by itself")
	for name, (_, _, roles) in PROFILES.items():
		for one, other, how, why in clashes(able(roles, rules_of)):
			say(f"  {how:6} {name}: {one} + {other}: {why}")
	say("\nTwo profiles together")
	for one, other, those in pairs_that_clash(rules_of):
		say(f"  {one} + {other}: " + "; ".join(f"{how}: {a} + {b}" for a, b, how, _ in those))
	say("\nLogins as they are today (PRIVATE)")
	held = {}
	for row in frappe.get_all("Has Role", filters={"parenttype": "User"}, fields=["parent", "role"]):
		held.setdefault(row.parent, set()).add(row.role)
	for login in frappe.get_all("User", filters={"enabled": 1, "user_type": "System User"}, pluck="name", order_by="name"):
		those = clashes(able(held.get(login, ()), rules_of))
		high = [f"{a} + {b}" for a, b, how, _ in those if how == "high"]
		say(f"  {login}: {len(high)} high, {len(those) - len(high)} medium" + (": " + "; ".join(high) if high else ""))


def main(argv):
	words = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in ("--matrix", "--gaps"))]
	if len(words) != 1:
		say("How to run: role_profiles.py <site> [--apply [--replace]] [--matrix FILE] [--gaps FILE] [--conflicts]")
		return 1
	import frappe

	frappe.init(site=words[0], sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run("--apply" in argv)
	try:
		if "--matrix" in argv or "--gaps" in argv or "--conflicts" in argv:
			if "--matrix" in argv:
				matrix(frappe, argv[argv.index("--matrix") + 1])
			if "--gaps" in argv:
				write_gaps(frappe, argv[argv.index("--gaps") + 1])
			if "--conflicts" in argv:
				show_conflicts(frappe)
			return 0
		say(f"site {words[0]}, Role Profiles for staff: {'APPLY' if run.apply else 'DRY RUN (reading only)'}")
		make_view_role(frappe, run)
		make_profiles(frappe, run, "--replace" in argv)
		verb = "changes made" if run.apply else "changes would be made"
		say(f"{run.changes} {verb}, {run.right} already right, {run.differs} listed for a person.")
		if run.apply:
			frappe.db.commit()
			frappe.clear_cache()
		return 2 if run.differs else 0
	except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
		say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}. Nothing from this run was kept.")
		return 1
	finally:
		frappe.db.rollback()
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
