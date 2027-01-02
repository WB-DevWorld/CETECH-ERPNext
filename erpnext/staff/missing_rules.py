"""Gives ERPNext's standard roles back what a site's own permission rules leave out, one part at a time.

Once a site has one rule of its own for a kind of record, ERPNext's standard rules for it count no more
(README.md, finding 15). A standard role that the site's rules do not name then gives nothing there, and a
Role Profile made of such roles is empty. `role_profiles.py --gaps` lists what is missing; this adds it.

  --part bills            what whoever books suppliers' bills needs: the accounts roles, on the Purchase
                          Invoice and on what its form asks for
  --part profiles         every role of the library in role_profiles.py, on every kind of record

For a role without any rule on a kind of record it adds the rule that ERPNext delivers, less Export and Import.
A role that has a rule there with less than the standard was given that by a person: it is listed and left.
Nothing is ever taken away, and a kind of record without rules of the site's own is not touched.

**A rule reaches everybody who holds the role, today.** So the dry run says for each rule how many enabled
desk logins hold the role, and how many of them could not do this before. Read those numbers first: a
part that widens what people may do now is the owner's decision.

With `--part profiles` a rule that lets somebody who holds the role today make, change, book, cancel or delete what
they could not before is listed and NOT added. A person reads it; --agreed then names the ones that are wanted.
Reading, choosing, reports and print are added as they are.

  (nothing)               dry run: reads only
  --only "Item,Bin"       these kinds of record only
  --leave "Item:Sales User,Bin:Stock User"    not these: somebody took the right away on purpose
  --agreed "Asset:Accounts User"              add these too, though they widen what holders may change today
  --keep FILE --apply     writes the rules as they stood and as they stand after to FILE, then does it, all or nothing
  --undo FILE [--apply]   puts them back. What a person changed since is named, and then nothing is put back

        ../env/bin/python /path/to/missing_rules.py <site> --part bills
        ../env/bin/python /path/to/missing_rules.py <site> --part bills --keep bills.json --apply
        ../env/bin/python /path/to/missing_rules.py <site> --undo bills.json --apply

After a backup, from the bench's `sites` folder, as plain Python. A second run changes nothing.
Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with things listed for a person.
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "companies"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import say  # noqa: E402
from role_profiles import PROFILES  # noqa: E402
from safeguards import changed_since, rules_kept  # noqa: E402
from staff_audit import RIGHTS, letters  # noqa: E402

BILLS_ROLES = ("Accounts User", "Accounts Manager")
# The Purchase Invoice and what its form reads: the goods, what was received, how it is taxed and counted.
BILLS_RECORDS = (
	"Purchase Invoice", "Purchase Receipt", "Item", "Supplier", "Buying Settings", "Purchase Taxes and Charges Template",
	"Price List", "Fiscal Year", "Account", "Cost Center", "Supplier Group",
)  # fmt: skip
PARTS = ("bills", "profiles")
NEVER = ("export", "import")
CHANGES = ("write", "create", "delete", "submit", "cancel", "amend")
WITH_VALUE = ("--part", "--only", "--leave", "--agreed", "--keep", "--undo")
HOW = "How to run: missing_rules.py <site> --part bills|profiles [--only KINDS] [--leave KIND:ROLE,...] [--agreed KIND:ROLE,...] [--keep FILE --apply] or --undo FILE [--apply]"


# ---------------------------------------------------------------- decisions (no database)


def split(text):
	return [word.strip() for word in (text or "").split(",") if word.strip()]


def read_words(argv):
	"""{site, part, only, leave, keep, undo, apply}, or the reason why the words can not be used."""
	given = {name: argv[i + 1] for i, name in enumerate(argv[:-1]) if name in WITH_VALUE}
	sites = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in WITH_VALUE)]
	unknown = [a for a in argv if a.startswith("--") and a not in (*WITH_VALUE, "--apply")]
	apply, undo, keep, part = "--apply" in argv, given.get("--undo"), given.get("--keep"), given.get("--part")
	if len(sites) != 1 or unknown or bool(part) == bool(undo) or (part and part not in PARTS):
		return HOW
	if apply and not undo and not keep:
		return "--apply needs --keep FILE: the way back"
	leave, agreed = ({tuple(p.strip() for p in pair.split(":", 1)) for pair in split(given.get(word))} for word in ("--leave", "--agreed"))
	if any(len(pair) != 2 for pair in leave | agreed):
		return "--leave and --agreed need KIND:ROLE, KIND:ROLE"
	return {"site": sites[0], "part": part, "only": split(given.get("--only")), "leave": leave, "agreed": agreed, "keep": keep, "undo": undo, "apply": apply}


def key_of(rule):
	return rule["role"], int(rule.get("permlevel") or 0), int(rule.get("if_owner") or 0)


def needs_a_person(part, kind, rule, new, agreed):
	"""Whether this rule waits for a person: holders could change something they could not before. `new`: the rights
	that are new to somebody who holds the role today. The part `bills` is itself such a decision."""
	return part == "profiles" and bool(set(new) & set(CHANGES)) and (kind, rule["role"]) not in agreed


def missing(standard, own, roles):
	"""(rules to add, [(role, level, what a person left out)]) for one kind of record with rules of its own."""
	have = {}
	for rule in own:
		have.setdefault(key_of(rule), set()).update(sign for right, sign in RIGHTS if rule.get(right))
	add, narrowed = [], []
	for rule in standard:
		if rule["role"] not in roles:
			continue
		key = key_of(rule)
		wanted = {sign for right, sign in RIGHTS if rule.get(right) and right not in NEVER}
		if key not in have:
			if wanted:
				add.append({k: v for k, v in rule.items() if k not in NEVER} | dict.fromkeys(NEVER, 0))
		elif wanted - have[key]:
			narrowed.append((*key[:2], "".join(sign for _, sign in RIGHTS if sign in wanted - have[key])))
	return add, narrowed


# ---------------------------------------------------------------- the site


def wanted_roles(part):
	return set(BILLS_ROLES) if part == "bills" else {role for _, _, roles in PROFILES.values() for role in roles}


def plan(frappe, words):
	"""{kind: rules to add}, {kind: narrowed}, for the kinds of record with rules of the site's own."""
	own = {}
	for rule in frappe.get_all("Custom DocPerm", fields=["*"], limit=0):
		own.setdefault(rule.parent, []).append(rule)
	roles = wanted_roles(words["part"]) & set(frappe.get_all("Role", filters={"disabled": 0}, pluck="name"))
	adds, narrowed = {}, {}
	for kind in sorted(own):
		if (words["part"] == "bills" and kind not in BILLS_RECORDS) or (words["only"] and kind not in words["only"]):
			continue
		standard = frappe.get_all("DocPerm", filters={"parent": kind}, fields=["*"], order_by="idx", limit=0)
		add, less = missing(standard, own[kind], roles)
		adds[kind] = [rule for rule in add if (kind, rule["role"]) not in words["leave"]]
		narrowed[kind] = less
	return {k: v for k, v in adds.items() if v}, {k: v for k, v in narrowed.items() if v}


def reach(frappe, kind, rule):
	"""(enabled desk logins that hold the role, how many get something they could not do before, which rights)."""
	logins = set(frappe.get_all("User", filters={"enabled": 1, "user_type": "System User", "name": ["!=", "Administrator"]}, pluck="name"))
	holders = logins & set(frappe.get_all("Has Role", filters={"parenttype": "User", "role": rule["role"]}, pluck="parent"))
	level, gains, new = int(rule.get("permlevel") or 0), 0, set()
	rules = [p for p in frappe.get_meta(kind).permissions if int(p.permlevel or 0) == level and (rule.get("if_owner") or not p.if_owner)]
	for login in holders:
		roles = set(frappe.get_roles(login))
		can = {right for p in rules if p.role in roles for right, _ in RIGHTS if p.get(right)}
		more = {right for right, _ in RIGHTS if rule.get(right)} - can
		gains += bool(more)
		new |= more
	return len(holders), gains, new


def add_rules(frappe, adds):
	boxes = [f.fieldname for f in frappe.get_meta("Custom DocPerm").fields if f.fieldtype == "Check"]
	for kind, rules in adds.items():
		for rule in rules:
			# Every box is named: Frappe ticks Export and more on a new rule by itself.
			frappe.get_doc(
				{"doctype": "Custom DocPerm", "parent": kind, "role": rule["role"], "permlevel": int(rule.get("permlevel") or 0)}
				| {box: int(rule.get(box) or 0) for box in boxes}
			).insert()


def standing(frappe, kinds):
	return json.loads(json.dumps({kind: rules_kept(frappe, kind) for kind in kinds}, default=str))


def put_back(frappe, before):
	for kind, rows in before.items():
		frappe.db.delete("Custom DocPerm", {"parent": kind})
		for row in rows:
			frappe.get_doc({"doctype": "Custom DocPerm", **row}).insert()


def undo(frappe, words):
	with open(words["undo"], encoding="utf-8") as f:
		kept = json.load(f)
	other = changed_since(kept["after"], standing(frappe, kept["after"]))
	if other:
		say("REFUSED: changed since by somebody: " + ", ".join(other) + ". Put these back by hand")
		return 1
	say("put back: " + ", ".join(kept["before"]))
	if not words["apply"]:
		say("Dry run: nothing was changed.")
		return 0
	put_back(frappe, kept["before"])
	wrong = changed_since(kept["before"], standing(frappe, kept["before"]))
	if wrong:
		raise ValueError("not put back exactly: " + ", ".join(wrong))
	frappe.db.commit()
	say("Done.")
	return 0


def give(frappe, words):
	found, narrowed = plan(frappe, words)
	adds, waiting = {}, 0
	for kind, rules in found.items():
		say(f"  {kind}")
		for rule in rules:
			holders, gains, new = reach(frappe, kind, rule)
			wait = needs_a_person(words["part"], kind, rule, new, words["agreed"])
			waiting += wait
			if not wait:
				adds.setdefault(kind, []).append(rule)
			level = f" level {rule['permlevel']}" if rule.get("permlevel") else ""
			say(f"    {'WAITS FOR A PERSON' if wait else 'add'}  {rule['role']}{level}: {letters(rule)}. {holders} logins hold the role, {gains} get something new")
	number = sum(len(rules) for rules in adds.values())
	for kind, those in narrowed.items():
		for role, level, less in those:
			say(f"  left  {kind}, {role} level {level}: a rule of the site gives less than ERPNext ({less}); a person decides")
	listed = sum(len(those) for those in narrowed.values())
	say(f"{number} rules {'to add' if not words['apply'] else 'added'} on {len(adds)} kinds of record, {waiting} wait for a person (--agreed), {listed} narrowed by a person. " + " ".join(f"{s}={r}" for r, s in RIGHTS))
	if words["apply"] and adds:
		before = standing(frappe, adds)
		add_rules(frappe, adds)
		frappe.clear_cache()
		if sum(len(rules) for rules in plan(frappe, words)[0].values()) != waiting:
			raise ValueError("a rule is still missing after adding it")
		after = standing(frappe, adds)
		for kind, rules in adds.items():
			if len(after[kind]) != len(before[kind]) + len(rules) or [r for r in before[kind] if r not in after[kind]]:
				raise ValueError(f"{kind}: more changed than was meant")
		with open(words["keep"], "x", encoding="utf-8") as f:
			json.dump({"part": words["part"], "before": before, "after": after}, f, indent=1)
		frappe.db.commit()
		say(f"Done. The way back: --undo {words['keep']} --apply")
	return 2 if listed or waiting else 0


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
		say(f"site {words['site']}, missing rules: {'APPLY' if words['apply'] else 'DRY RUN (reading only)'}")
		return undo(frappe, words) if words["undo"] else give(frappe, words)
	except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
		say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}. Nothing from this run was kept.")
		return 1
	finally:
		frappe.db.rollback()
		frappe.clear_cache()
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
