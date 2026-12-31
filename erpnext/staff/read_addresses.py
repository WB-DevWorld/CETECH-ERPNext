"""Stock staff may read an address: what ERPNext asks of whoever makes a Delivery Note or receives goods.

What was seen (practice system, 26 Dec 2026, a storekeeper signed in through a browser, role Stock User):
"Orders and Shops" listed an order to pack, the order's Sales Order offered Make its Delivery Note, and
the press ended in ERPNext's "Not permitted: ... does not have access to this document: Address". The
goods could be packed and never booked out by the person who packed them.

Why, read in ERPNext 16.60 and Frappe 16.60. ERPNext lets Stock User, Stock Manager, Delivery User and
Delivery Manager make and submit a Delivery Note, and Stock User and Stock Manager a Purchase Receipt.
Making either one, and every later save of it, fills in the customer's or supplier's address
(`erpnext/accounts/party.py`, `set_address_details`), and that asks whether the person may read the
Address (`frappe/contacts/doctype/address/address.py`, `render_address`). Frappe lets these roles read
an Address: Sales User, Purchase User, Maintenance User, Accounts User and System Manager, and anybody
the Address they made themselves. So a person who holds a stock role and none of those can make a
Delivery Note only for a customer without an address, and receive goods only from a supplier without
one. Tried on the practice system: with reading alone given to Stock User, the same storekeeper made
and submitted the Delivery Note.

What it sets: for each role below, one rule on Address that gives reading and nothing else (level 0).
The holders can then open an address and see it on a Delivery Note or Purchase Receipt. They cannot
change, make, delete, export or print a list of addresses with this rule. An address is personal data
of a customer: this is the owner's decision for each site, and the dry run says how many people it is
about.

Frappe ticks Export on every new rule by itself (the box's own default), in the Role Permission
Manager too, and Export lets its holder download the whole list as a file. This script unticks it on
the rule it makes. The first version of this script (26 Dec 2026, up to commit 32252a1) did not: a
site it was applied on has Read and Export on these roles. A run of this version finds such a rule,
says so in the dry run, and with --apply unticks what Frappe ticked by itself, so that reading is
what is left.

  Stock User, Stock Manager      the defaults: the roles of a storekeeper
  --also "Delivery User,Delivery Manager"    more roles. These two may make Delivery Notes in ERPNext
                                             and meet the same refusal
  --only "Stock User"            these roles only
  --take-back                    the way back: the rule is removed from each role where it gives
                                 reading only, or reading and what Frappe ticked by itself. A rule
                                 that gives more was changed by a person, and is listed and left

A role is listed and left, and the run goes on, when the site has no such role or it is switched off.
A role that may read an Address already, by a rule of ERPNext or one a person made, is right as it is,
unless its own rule gives exactly reading and what Frappe ticks by itself: that one is narrowed.
A role that every signed-in person holds (All, Desk User, Guest, Administrator) is refused outright.

To know before applying. The first rule a site makes for a kind of record copies ERPNext's own rules
for it into the site's own (Custom DocPerm), and from then on the site's rules count for that kind of
record: a later change by ERPNext to who may read an Address is not picked up by itself. That is how
the Role Permission Manager works for every rule a person makes there; the run says when this is the
first such rule for Address. --take-back removes the rule and leaves the copies, which say what
ERPNext said.

After the roles, the run counts the people who work at the desk and hold a role that makes Delivery
Notes or Purchase Receipts: how many of them may read an Address today, and how many may once this is
applied. It prints numbers, never a login.

What this does not reach: who may make a Delivery Note or a Purchase Receipt (ERPNext's own rules,
unchanged), the Contact of a customer (not asked for when the document is made or saved), and what
the store app's pages show: those are the store app's.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/read_addresses.py <site>                # dry run: reads only
        ../env/bin/python /path/to/read_addresses.py <site> --apply
        ../env/bin/python /path/to/read_addresses.py <site> --take-back --apply

A second run changes nothing. With --apply it writes in one go: if a role fails, nothing is kept.
Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with things listed for a
person.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "companies"))
from business_companies import Run, say  # noqa: E402

ADDRESS = "Address"
# The roles of a storekeeper. ERPNext lets both make Delivery Notes and Purchase Receipts.
ROLES = ("Stock User", "Stock Manager")
# What the holders of those roles make that carries a customer's or a supplier's address.
MADE_BY_THEM = ("Delivery Note", "Purchase Receipt")
# Roles that every signed-in person holds (Frappe gives them by itself), and the two nobody is given.
EVERYBODY = ("All", "Desk User", "Guest", "Administrator")
# The one right this script gives.
READ = "read"
# Rights of a rule that say nothing about what its holder may do with a record.
NOT_A_RIGHT = ("if_owner",)


# ---------------------------------------------------------------- decisions (no database)


def names(text):
	"""'A, B,,A' -> ['A', 'B']: the names of a list typed with commas, each once, in the order typed."""
	out = []
	for name in (text or "").split(","):
		name = name.strip()
		if name and name not in out:
			out.append(name)
	return out


def chosen(also, only):
	"""The roles of this run: the defaults and --also, or of those the ones --only names.

	Returns (roles, refused): a role that everybody holds is never given the rule, and a role that
	--only names without its being a default or in --also is a slip of the hand."""
	roles = [*ROLES, *[role for role in also if role not in ROLES]]
	refused = [role for role in roles if role in EVERYBODY]
	if only:
		refused += [role for role in only if role not in roles and role not in refused]
		roles = [role for role in roles if role in only]
	return [role for role in roles if role not in refused], refused


def level_0(rules):
	"""The rules that count for a whole record: level 0. Higher levels are about single boxes."""
	return [rule for rule in rules if not int(rule.get("permlevel") or 0)]


def ticked(rule, rights):
	"""The rights one rule gives, as a set of their names."""
	return {right for right in rights if right not in NOT_A_RIGHT and rule.get(right)}


def readers(rules):
	"""The roles that may read any record of the kind, from its rules in force.

	A rule that counts only for records the person made (If Owner) does not make a reader: a
	storekeeper did not make the customer's address."""
	return {rule["role"] for rule in level_0(rules) if rule.get(READ) and not rule.get("if_owner")}


def makers(rules):
	"""The roles that may make a record of the kind."""
	return {rule["role"] for rule in level_0(rules) if rule.get("create")}


def own_rule(rules, role):
	"""The rule this script makes for a role, or the one standing in its place: level 0, for every
	record (not If Owner)."""
	for rule in level_0(rules):
		if rule["role"] == role and not rule.get("if_owner"):
			return rule
	return None


def by_itself_only(rule, rights, by_itself):
	"""What a rule gives beyond reading, when all of it is what Frappe ticks on a new rule by itself:
	the rule as `add_permission` or the Role Permission Manager leaves it, which nobody chose box by
	box. An empty set for a rule that gives reading only, and for one that gives anything else."""
	more = ticked(rule, rights) - {READ}
	return more if more and more <= set(by_itself) else set()


def decide(role, row, rules, rights=(), by_itself=()):
	"""What to do for one role. Returns (kind, words): 'give', 'narrow', 'right', 'left' or 'differs'.

	`row` is the Role as the site has it, or None; `rules` are the rules in force for Address;
	`rights` the names of the rights a rule can give and `by_itself` those Frappe ticks on a new one."""
	if not row:
		return "left", "the site has no such role"
	if row.get("disabled"):
		return "left", "the role is switched off"
	if role in readers(rules):
		own = own_rule(rules, role)
		more = by_itself_only(own, rights, by_itself) if own and own.get("custom") else set()
		if more:
			return "narrow", f"may read an address, and its rule also gives {', '.join(sorted(more))}, which Frappe ticked by itself"
		return "right", "may read an address already"
	if own_rule(rules, role):
		# A rule for every record that does not give reading: a person unticked it. Theirs to change.
		return "differs", "a rule for this role exists with reading unticked; a person made it so"
	return "give", "may not read an address"


def take_back(role, rule, rights, by_itself=()):
	"""What --take-back does for one role. Returns (kind, words): 'remove', 'right' or 'differs'."""
	if not rule:
		return "right", "has no rule of its own on Address"
	if not rule.get("custom"):
		return "right", "reads an address by ERPNext's own rule, which this script never made"
	gives = ticked(rule, rights)
	if gives == {READ}:
		return "remove", "its rule gives reading only"
	if not gives:
		return "remove", "its rule gives nothing"
	left = by_itself_only(rule, rights, by_itself)
	if left and READ in gives:
		return "remove", f"its rule gives reading, and {', '.join(sorted(left))} that Frappe ticked by itself"
	more = ", ".join(sorted(gives - {READ}))
	return "differs", f"its rule also gives {more}: a person changed it, so it is left"


def count_people(people, make, read):
	"""Of the people who hold a role that makes the documents: (how many, how many of them may read).

	`people` is a list of sets of roles; `make` and `read` are sets of roles."""
	those = [roles for roles in people if roles & make]
	return len(those), len([roles for roles in those if roles & read])


# ---------------------------------------------------------------- the site


def parse(argv):
	"""Returns (site, apply, back, roles, refused)."""
	opts = {"--also": "", "--only": ""}
	flags = {"--apply": False, "--take-back": False}
	site = None
	it = iter(argv)
	for a in it:
		if a in flags:
			flags[a] = True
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
	roles, refused = chosen(names(opts["--also"]), names(opts["--only"]))
	return site, flags["--apply"], flags["--take-back"], roles, refused


def rights_of_a_rule(frappe):
	"""The names of the rights a rule can give, as this Frappe has them."""
	return [f.fieldname for f in frappe.get_meta("Custom DocPerm").fields if f.fieldtype == "Check"]


def rules_in_force(frappe, doctype):
	"""The rules that count for one kind of record: the site's own once it has any, else ERPNext's
	(`frappe/permissions.py`, `get_valid_perms`). Each carries `custom`: whether it is the site's."""
	own = frappe.get_all("Custom DocPerm", filters={"parent": doctype}, fields=["*"])
	if own:
		return [{**row, "custom": 1} for row in own]
	return [{**row, "custom": 0} for row in frappe.get_all("DocPerm", filters={"parent": doctype}, fields=["*"])]


def roles_of_the_site(frappe, wanted):
	rows = frappe.get_all("Role", filters={"name": ["in", list(wanted)]}, fields=["name", "disabled"])
	return {row.name: row for row in rows}


def ticked_by_itself(frappe):
	"""The rights Frappe ticks on a new rule without being asked, reading left out: the boxes of a rule
	whose own default is ticked. On Frappe 16 that is Export."""
	fields = frappe.get_meta("Custom DocPerm").fields
	return {
		f.fieldname
		for f in fields
		if f.fieldtype == "Check" and f.fieldname != READ and str(f.default or "0").strip() == "1"
	}


def keep_reading_only(frappe, name, rights):
	"""Unticks every right of one rule except reading. Returns what it unticked."""
	rule = frappe.get_doc("Custom DocPerm", name)
	more = sorted(ticked(rule.as_dict(), rights) - {READ})
	for right in more:
		rule.set(right, 0)
	if more:
		rule.save(ignore_permissions=True)
	frappe.clear_cache(doctype=ADDRESS)
	return more


def give(frappe, role, rights):
	"""One rule for the role that gives reading and nothing else. `add_permission` makes the rule as the
	Role Permission Manager does, with what Frappe ticks by itself; that is unticked at once. Only a role
	without a rule of its own for every record gets here (`decide`), so the rule found is the new one."""
	from frappe.permissions import add_permission

	add_permission(ADDRESS, role, 0)
	for name in frappe.get_all(
		"Custom DocPerm", filters={"parent": ADDRESS, "role": role, "permlevel": 0, "if_owner": 0}, pluck="name"
	):
		keep_reading_only(frappe, name, rights)


def remove(frappe, rule):
	frappe.delete_doc("Custom DocPerm", rule["name"], ignore_permissions=True, force=True)
	frappe.clear_cache(doctype=ADDRESS)


def give_reading(frappe, run, roles):
	"""Returns (the roles that read an address before this run, those that do once it is applied)."""
	found = roles_of_the_site(frappe, roles)
	rules = rules_in_force(frappe, ADDRESS)
	rights, by_itself = rights_of_a_rule(frappe), ticked_by_itself(frappe)
	first = not any(rule.get("custom") for rule in rules)
	before, after = readers(rules), readers(rules)
	for role in roles:
		kind, words = decide(role, found.get(role), rules, rights, by_itself)
		if kind == "right":
			run.ok(f"{role}: {words}")
		elif kind == "left":
			say(f"{role}: {words}, so it is left")
		elif kind == "differs":
			run.differ(role, words)
		elif kind == "narrow":
			run.change(f"{role}: {words}. Unticked, so that the rule gives reading and nothing else")
			if run.apply:
				keep_reading_only(frappe, own_rule(rules, role)["name"], rights)
		else:
			run.change(f"{role}: {words}. A rule that gives reading an Address, and nothing else")
			after.add(role)
			if run.apply:
				give(frappe, role, rights)
	if first and run.changes:
		say(
			"To know: this is the site's first own rule for Address. ERPNext's rules for it are copied into the "
			"site's own with it, and the site's own count from now on."
		)
	return before, after


def take_reading_back(frappe, run, roles):
	"""Returns (the roles that read an address before this run, those that do once it is applied)."""
	rules = rules_in_force(frappe, ADDRESS)
	rights, by_itself = rights_of_a_rule(frappe), ticked_by_itself(frappe)
	before, after = readers(rules), readers(rules)
	for role in roles:
		rule = own_rule(rules, role)
		kind, words = take_back(role, rule, rights, by_itself)
		if kind == "right":
			run.ok(f"{role}: {words}")
		elif kind == "differs":
			run.differ(role, words)
		else:
			run.change(f"{role}: {words}. The rule is removed")
			after.discard(role)
			if run.apply:
				remove(frappe, rule)
	return before, after


def people_of_the_site(frappe):
	"""The roles of each person who is switched on and works at the desk, as a list of sets."""
	users = frappe.get_all(
		"User",
		filters={"enabled": 1, "user_type": "System User", "name": ["not in", ["Administrator", "Guest"]]},
		pluck="name",
	)
	held = {}
	for row in frappe.get_all("Has Role", filters={"parenttype": "User", "parent": ["in", users]}, fields=["parent", "role"]):
		held.setdefault(row.parent, set()).add(row.role)
	return [held.get(user, set()) for user in users]


def who_it_is_about(frappe, run, before, after):
	make = set()
	for doctype in MADE_BY_THEM:
		make |= makers(rules_in_force(frappe, doctype))
	people = people_of_the_site(frappe)
	held, may_before = count_people(people, make, before)
	_, may_after = count_people(people, make, after)
	say(f"People at the desk who hold a role that makes a {' or a '.join(MADE_BY_THEM)}: {held}.")
	say(f"  Could read an address before this run: {may_before}. Refused when the document carried one: {held - may_before}.")
	verb = "now" if run.apply else "once this is applied"
	say(f"  May read an address {verb}: {may_after}. Still refused: {held - may_after}.")


def main(argv):
	site, apply, back, roles, refused = parse(argv)
	if refused:
		say(f"REFUSED: {', '.join(refused)}: a role everybody holds, or one named by --only that is not among the roles of this run. Nothing done")
		return 1
	if not roles:
		say("REFUSED: no role is left to look at. Nothing done")
		return 1
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		what = "the way back" if back else "stock staff may read an address"
		say(f"site {site}, {what}: {'APPLY' if apply else 'DRY RUN (reading only)'}; roles: {', '.join(roles)}")
		try:
			before, after = take_reading_back(frappe, run, roles) if back else give_reading(frappe, run, roles)
			who_it_is_about(frappe, run, before, after)
		except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
			frappe.db.rollback()
			say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}")
			say("Nothing from this run was kept.")
			return 1
		verb = "changes made" if apply else "changes would be made"
		say(f"{'Applied' if apply else 'Dry run'}: {run.changes} {verb}, {run.right} already right, {run.differs} differ.")
		if apply:
			frappe.db.commit()
			# Frappe remembers each kind of record's rules and each person's rights: forget them once
			# more, now that the change is kept.
			frappe.clear_cache(doctype=ADDRESS)
		else:
			frappe.db.rollback()
			say("Nothing was written.")
		return 2 if run.differs else 0
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
