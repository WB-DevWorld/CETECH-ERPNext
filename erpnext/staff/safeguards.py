"""What no Role Profile can stop: a person who approves their own leave, or reads a colleague's pay.

A Role Profile says what somebody may do. Three things stay open whatever profile a person holds, because
ERPNext and Frappe HR leave them open (seen on a practice site, README.md, findings 6, 9 and 10). Two are
closed here by settings of ERPNext's own, one at a time, and can be put back:

  leave    HR Settings: nobody approves their own leave or their own expenses. A person who has no approver
           but themselves then waits: give everybody at the top another approver first.
  pay      the boxes about pay and the bank on the employee's record are read and changed by HR Manager
           only, and HR User loses the records of the module Payroll. What an HR officer needs (people,
           leave, attendance) stays. Without it the role Employee reads the pay box of every colleague
           whose record it can open. An HR Manager can still change their own: that one is watched.

The third, a buyer who approves their own order, is step E4 of `../pim/setup_settings.py`: an approval rule
above an amount that the owner decided. The store app's pages follow such a rule.

  (nothing)               dry run of the parts named with --only (both without it). It makes the changes, reads
                          them back and rolls them back: try it on a copy, not on a site people work on
  --only leave            this part
  --keep FILE --apply     writes how it stood and how it stands after to FILE, then does it, all or nothing
  --undo FILE [--apply]   puts it back. What a person changed since is named, and then nothing is put back

        ../env/bin/python /path/to/safeguards.py <site> --only leave
        ../env/bin/python /path/to/safeguards.py <site> --only pay --keep pay.json --apply
        ../env/bin/python /path/to/safeguards.py <site> --undo pay.json --apply

To know before `pay`: the first rule a site makes for a kind of record copies ERPNext's own rules for it into
the site's own, and those count from then on. Putting it back removes the copies where there were none.
After a backup, from the bench's `sites` folder, as plain Python.
Exit codes: 0 finished; 1 refused or failed, nothing written.
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "companies"))
from business_companies import say  # noqa: E402

PARTS = ("leave", "pay")
OWN = ("prevent_self_leave_approval", "prevent_self_expense_approval")
PAY_BOXES = ("salary_mode", "salary_currency", "ctc", "bank_name", "bank_ac_no", "iban")
PAY_LEVEL = 1
SEES_PAY, NO_PAY = "HR Manager", "HR User"
WITH_VALUE = ("--only", "--keep", "--undo")


# ---------------------------------------------------------------- decisions (no database)


def read_words(argv):
	"""{site, parts, keep, undo, apply}, or the reason why the words can not be used."""
	given = {name: argv[i + 1] for i, name in enumerate(argv[:-1]) if name in WITH_VALUE}
	sites = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in WITH_VALUE)]
	apply, undo, keep = "--apply" in argv, given.get("--undo"), given.get("--keep")
	parts = [p.strip() for p in given.get("--only", ",".join(PARTS)).split(",") if p.strip()]
	if len(sites) != 1 or [p for p in parts if p not in PARTS] or not parts:
		return "How to run: safeguards.py <site> [--only leave,pay] [--keep FILE --apply] or --undo FILE [--apply]"
	if apply and not undo and not keep:
		return "--apply needs --keep FILE: the way back"
	return {"site": sites[0], "parts": parts, "keep": keep, "undo": undo, "apply": apply}


def changed_since(after, now):
	"""What stands otherwise than this script left it."""
	return sorted(key for key in after if after[key] != now.get(key))


# ---------------------------------------------------------------- the site


def rules_kept(frappe, kind):
	"""The site's own permission rules for a kind of record, without their names and dates."""
	leave_out = {"name", "owner", "creation", "modified", "modified_by", "docstatus", "idx", "doctype"}
	rows = frappe.get_all("Custom DocPerm", filters={"parent": kind}, fields=["*"], order_by="permlevel, role, creation")
	return [{k: v for k, v in row.items() if k not in leave_out and not k.startswith("_")} for row in rows]


def pay_kinds(frappe):
	"""The kinds of record of the module Payroll on which HR User has a rule."""
	kinds = frappe.get_all("DocType", filters={"module": "Payroll", "istable": 0}, pluck="name", order_by="name")
	return [kind for kind in kinds if any(p.role == NO_PAY for p in frappe.get_meta(kind).permissions)]


def level(frappe, box):
	return frappe.db.get_value("Property Setter", {"doc_type": "Employee", "field_name": box, "property": "permlevel"}, "value")


def standing(frappe, parts, kinds):
	"""How these parts stand: {key: value}, as it goes into the file and is compared later."""
	now = {}
	if "leave" in parts:
		now |= {f"HR Settings:{box}": int(frappe.db.get_single_value("HR Settings", box) or 0) for box in OWN}
	if "pay" in parts:
		now |= {f"box:{box}": level(frappe, box) for box in PAY_BOXES}
		now |= {f"rules:{kind}": rules_kept(frappe, kind) for kind in ("Employee", *kinds)}
	return json.loads(json.dumps(now, default=str))


def close_leave(frappe):
	settings = frappe.get_doc("HR Settings")
	for box in OWN:
		if not settings.meta.has_field(box):
			raise ValueError(f"HR Settings has no box {box}")
		settings.set(box, 1)
	settings.save()


def set_level(frappe, box, wanted):
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	if wanted is None:
		frappe.db.delete("Property Setter", {"doc_type": "Employee", "field_name": box, "property": "permlevel"})
	else:
		make_property_setter("Employee", box, "permlevel", wanted, "Int")


def close_pay(frappe, kinds):
	from frappe.permissions import add_permission, setup_custom_perms

	for box in PAY_BOXES:
		set_level(frappe, box, PAY_LEVEL)
	frappe.clear_cache(doctype="Employee")
	setup_custom_perms("Employee")
	where = {"parent": "Employee", "role": SEES_PAY, "permlevel": PAY_LEVEL}
	if not frappe.db.exists("Custom DocPerm", where):
		add_permission("Employee", SEES_PAY, PAY_LEVEL)
	rule = frappe.get_doc("Custom DocPerm", where)
	# Frappe ticks Export on a new rule by itself (read_addresses.py): only reading and writing are meant.
	rule.update({box.fieldname: int(box.fieldname in ("read", "write")) for box in rule.meta.fields if box.fieldtype == "Check"})
	rule.save()
	for kind in kinds:
		setup_custom_perms(kind)
		frappe.db.delete("Custom DocPerm", {"parent": kind, "role": NO_PAY})


def put_back(frappe, before):
	for key, was in before.items():
		what, _, name = key.partition(":")
		if what == "HR Settings":
			frappe.db.set_single_value("HR Settings", name, was)
		elif what == "box":
			set_level(frappe, name, was)
		elif what == "rules":
			frappe.db.delete("Custom DocPerm", {"parent": name})
			for row in was:
				frappe.get_doc({"doctype": "Custom DocPerm", **row}).insert()


def tell(before, after):
	"""One line for what changes; the site's rules are named by role, never by person."""
	same = 0
	for key in before:
		if before[key] == after[key]:
			same += 1
			continue
		what, _, name = key.partition(":")
		if what == "rules":
			who = lambda rows: {(r["role"], int(r.get("permlevel") or 0)) for r in rows}  # noqa: E731
			if before[key]:
				gone, new = who(before[key]) - who(after[key]), who(after[key]) - who(before[key])
				say(f"  {name}: rules taken away: {sorted(gone) or 'none'}; new: {sorted(new) or 'none'}")
			else:
				say(f"  {name}: ERPNext's own rules are copied into the site's; {NO_PAY} level 0: {'kept' if (NO_PAY, 0) in who(after[key]) else 'left out'}; {SEES_PAY} level {PAY_LEVEL}: {'yes' if (SEES_PAY, PAY_LEVEL) in who(after[key]) else 'no'}")
		else:
			say(f"  {key}: {before[key] or 0} -> {after[key] or 0}")
	say(f"{len(before) - same} changes, {same} already so.")


def main(argv):
	words = read_words(argv)
	if isinstance(words, str):
		say(words)
		return 1
	if words["keep"] and os.path.exists(words["keep"]):
		say(f"REFUSED: {words['keep']} is there already; it may be the only way back of an earlier run. Name another file")
		return 1
	import frappe

	frappe.init(site=words["site"], sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		say(f"site {words['site']}, safeguards: {'APPLY' if words['apply'] else 'DRY RUN (nothing is kept)'}")
		if words["undo"]:
			with open(words["undo"], encoding="utf-8") as f:
				kept = json.load(f)
			parts, kinds = kept["parts"], kept["kinds"]
			before = standing(frappe, parts, kinds)
			other = changed_since(kept["after"], before)
			if other:
				say("REFUSED: changed since by somebody: " + ", ".join(other) + ". Put these back by hand")
				return 1
			put_back(frappe, kept["before"])
		else:
			parts, kinds = words["parts"], pay_kinds(frappe) if "pay" in words["parts"] else []
			before = standing(frappe, parts, kinds)
			if "leave" in parts:
				close_leave(frappe)
			if "pay" in parts:
				close_pay(frappe, kinds)
		frappe.clear_cache()
		after = standing(frappe, parts, kinds)
		if words["undo"] and changed_since(kept["before"], after):
			raise ValueError("not put back exactly: " + ", ".join(changed_since(kept["before"], after)))
		tell(before, after)
		if not words["apply"]:
			say("Nothing was kept.")
			return 0
		if words["keep"]:
			with open(words["keep"], "x", encoding="utf-8") as f:
				json.dump({"parts": parts, "kinds": kinds, "before": before, "after": after}, f, indent=1)
		frappe.db.commit()
		say("Done." + (f" The way back: --undo {words['keep']} --apply" if words["keep"] else ""))
		return 0
	except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
		say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}. Nothing from this run was kept.")
		return 1
	finally:
		frappe.db.rollback()
		frappe.clear_cache()
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
