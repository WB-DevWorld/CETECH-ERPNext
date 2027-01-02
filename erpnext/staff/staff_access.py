"""Gives each member of staff their Role Profiles and companies, from a list, with a way back.

  Employee -> companies -> one or more Role Profiles -> what they may do

The list is a CSV file with these columns. It names staff, so it is private and never goes into a repository:

  login       the login name
  profiles    one or more names of role_profiles.py, with ; between them
  companies   the companies this person works for, with ; between them, the main one first; ALL for every one

What it does for each line, all of it by ERPNext's own means:

- the login gets exactly these profiles. **Frappe then takes away every role that is in none of them**, so
  the dry run names the roles each person would lose and gain. Read it before anything is applied;
- "Employee Self-Service" is added for whoever has an active employee record: without it ERPNext takes the
  role Employee away again;
- a User Permission for each company, and none for the others. Records without a company (customers,
  suppliers, items) stay visible to all;
- a User Permission for the person's own employee record, so that nobody reads a colleague's record or pay
  through the role Employee. Whoever does HR has none, because they work on everybody's record.

It refuses the whole list, and writes nothing, when a line is wrong: a login that does not exist or is
switched off, an unknown profile or company, a login used by another system (it has an API key), a login
named twice, or a list after which nobody could administer the site. Administrator is never touched.

  (nothing)          dry run: reads only
  --apply            first writes how everybody stands today to --keep FILE, then does it, all or nothing
  --undo FILE        puts back what such a file says (a dry run without --apply)

        ../env/bin/python /path/to/staff_access.py <site> --list staff.csv
        ../env/bin/python /path/to/staff_access.py <site> --list staff.csv --keep before.json --apply
        ../env/bin/python /path/to/staff_access.py <site> --undo before.json --apply

After a backup, from the bench's `sites` folder, as plain Python. People who are signed in have their new
rights at the next page. Frappe keeps each change in its Permission Log.
Exit codes: 0 finished; 1 refused or failed, nothing written.
"""

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from role_profiles import EVERYBODY, PROFILES, able, clashes, reader, say  # noqa: E402

ALL = "ALL"
HR = ("HR Officer", "HR Manager")
ADMIN = "System Manager"
UNTOUCHED = ("Administrator", "Guest")
KEPT_BY_US = ("Company", "Employee")


# ---------------------------------------------------------------- decisions (no database)


def split(text):
	return list(dict.fromkeys(part.strip() for part in (text or "").split(";") if part.strip()))


def read_list(rows):
	"""CSV rows -> [{login, profiles, companies}]. Empty lines are passed over."""
	return [
		{"login": (r.get("login") or "").strip().lower(), "profiles": split(r.get("profiles")), "companies": split(r.get("companies"))}
		for r in rows
		if any((v or "").strip() for v in r.values() if isinstance(v, str))
	]


def problems(plan, logins, profiles, companies):
	"""Why a list may not be used. `logins`: {login: {enabled, api_key, user_type}}."""
	out, seen = [], set()
	for number, line in enumerate(plan, 2):
		who, at = line["login"], f"line {number}"
		found = logins.get(who)
		if not who or who in {name.lower() for name in UNTOUCHED}:
			out.append(f"{at}: no login, or one that is never touched")
			continue
		if who in seen:
			out.append(f"{at}: {who} is in the list twice")
		seen.add(who)
		if not found:
			out.append(f"{at}: the site has no login {who}")
		elif not found["enabled"]:
			out.append(f"{at}: {who} is switched off")
		elif found.get("api_key"):
			out.append(f"{at}: {who} has an API key: another system may sign in with it. Leave it out of the list")
		out += [f"{at}: no Role Profile {p}" for p in line["profiles"] if p not in profiles]
		if not line["profiles"]:
			out.append(f"{at}: no profile. Taking the last one away takes no role away: switch the login off instead")
		if not line["companies"]:
			out.append(f"{at}: no company. Write {ALL} for every company")
		if ALL in line["companies"] and len(line["companies"]) > 1:
			out.append(f"{at}: {ALL} and a company")
		out += [f"{at}: no company {c}" for c in line["companies"] if c != ALL and c not in companies]
	return out


def target(line, employee, roles_in):
	"""What a line comes to: profiles, roles, and the User Permissions as (kind, value, default)."""
	profiles = list(line["profiles"])
	if employee and EVERYBODY not in profiles:
		profiles.insert(0, EVERYBODY)
	if not employee and EVERYBODY in profiles:
		profiles.remove(EVERYBODY)
	roles = sorted({role for p in profiles for role in roles_in[p]})
	limits = [] if ALL in line["companies"] else [("Company", c, int(i == 0)) for i, c in enumerate(line["companies"])]
	if employee and not set(profiles) & set(HR):
		limits.append(("Employee", employee, 0))
	return {"profiles": profiles, "roles": roles, "limits": limits}


def administrators_left(now, plan_roles):
	"""Enabled logins that hold System Manager once the list is applied, Administrator not counted."""
	after = {login: set(roles) for login, roles in now.items()} | {login: set(roles) for login, roles in plan_roles.items()}
	return sorted(login for login, roles in after.items() if ADMIN in roles and login not in UNTOUCHED)


def hides_items(plan, owner_field):
	"""What is wrong when a list keeps somebody to a company while the owner named on an Item hides it from them."""
	if not owner_field or owner_field["ignore_user_permissions"] or all(ALL in line["companies"] for line in plan):
		return []
	return ["the box Owning business on Item hides another company's goods from whoever is kept to one company, also where that company sells them. First run receipts/receipt_templates.py <site> --apply"]


# ---------------------------------------------------------------- the site


def standing(frappe, login):
	"""How one login stands: what --undo needs."""
	user = frappe.get_doc("User", login)
	limits = frappe.get_all(
		"User Permission",
		filters={"user": login, "allow": ("in", KEPT_BY_US)},
		fields=["allow", "for_value", "is_default", "apply_to_all_doctypes", "applicable_for", "hide_descendants"],
		order_by="allow, for_value",
	)
	return {"profiles": [r.role_profile for r in user.role_profiles], "roles": sorted(r.role for r in user.roles), "limits": [dict(row) for row in limits]}


def put(frappe, login, wanted):
	"""Gives a login these profiles, roles and User Permissions, by ERPNext's own records."""
	user = frappe.get_doc("User", login)
	user.set("role_profiles", [{"role_profile": p} for p in wanted["profiles"]])
	user.set("roles", [{"role": role} for role in wanted["roles"]])
	user.save()
	key = lambda row: (row["allow"], row["for_value"], int(row.get("is_default") or 0), int(row.get("apply_to_all_doctypes") or 0), row.get("applicable_for") or "")  # noqa: E731
	have = {key(row): row["name"] for row in frappe.get_all("User Permission", filters={"user": login, "allow": ("in", KEPT_BY_US)}, fields=["name", "allow", "for_value", "is_default", "apply_to_all_doctypes", "applicable_for"])}
	want = {key(row): row for row in wanted["limits"]}
	for gone in set(have) - set(want):
		frappe.delete_doc("User Permission", have[gone])
	for new in set(want) - set(have):
		frappe.get_doc({"doctype": "User Permission", "user": login, **want[new]}).insert()
	frappe.clear_cache(user=login)


def as_rows(limits):
	return [{"allow": kind, "for_value": value, "is_default": default, "apply_to_all_doctypes": 1} for kind, value, default in limits]


def show(login, now, then, rules_of):
	lost, gained = sorted(set(now["roles"]) - set(then["roles"])), sorted(set(then["roles"]) - set(now["roles"]))
	before = [f"{row['allow']} {row['for_value']}" for row in now["limits"]]
	after = [f"{row['allow']} {row['for_value']}" for row in then["limits"]]
	say(f"\n{login}")
	say(f"  profiles  {', '.join(now['profiles']) or 'none'}  ->  {', '.join(then['profiles']) or 'none'}")
	say(f"  loses     {len(lost)} roles: {', '.join(lost) or 'none'}")
	say(f"  gains     {len(gained)} roles: {', '.join(gained) or 'none'}")
	say(f"  kept to   {', '.join(before) or 'nothing'}  ->  {', '.join(after) or 'nothing (every company)'}")
	for one, other, how, why in clashes(able(then["roles"], rules_of)):
		say(f"  CLASH     {how}: {one} + {other}: {why}")


def value(argv, name):
	return argv[argv.index(name) + 1] if name in argv[:-1] else None


def main(argv):
	site = next((a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in ("--list", "--keep", "--undo"))), None)
	path, keep, undo, apply = value(argv, "--list"), value(argv, "--keep"), value(argv, "--undo"), "--apply" in argv
	if not site or bool(path) == bool(undo) or (path and apply and not keep):
		say("How to run: staff_access.py <site> --list FILE [--keep FILE --apply]  or  --undo FILE [--apply]")
		return 1
	if keep and os.path.exists(keep):
		say(f"REFUSED: {keep} is there already; it may be the only way back of an earlier run. Name another file")
		return 1
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		say(f"PRIVATE: names staff. Site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		rules_of = reader(frappe)
		if undo:
			with open(undo, encoding="utf-8") as f:
				then = json.load(f)
			gone = [login for login in then if not frappe.db.exists("User", login)]
			if gone:
				say(f"REFUSED: no login {', '.join(gone)}")
				return 1
		else:
			with open(path, encoding="utf-8-sig", newline="") as f:
				plan = read_list(csv.DictReader(f))
			users = {u.name.lower(): u for u in frappe.get_all("User", fields=["name", "enabled", "api_key", "user_type"], limit=0)}
			site_profiles = {p: [r.role for r in frappe.get_doc("Role Profile", p).roles] for p in PROFILES if frappe.db.exists("Role Profile", p)}
			wrong = problems(plan, users, site_profiles, frappe.get_all("Company", pluck="name"))
			wrong += hides_items(plan, frappe.db.get_value("Custom Field", {"dt": "Item", "fieldname": "owning_company"}, ["ignore_user_permissions"], as_dict=True))
			employees = {e.user_id.lower(): e.name for e in frappe.get_all("Employee", filters={"status": "Active", "user_id": ("is", "set")}, fields=["name", "user_id"], limit=0)}
			if plan and EVERYBODY not in site_profiles:
				wrong.append(f"the site has no Role Profile {EVERYBODY}: run role_profiles.py first")
			if not plan:
				wrong.append("the list is empty")
			if wrong:
				say("REFUSED, nothing done:\n  " + "\n  ".join(wrong))
				return 1
			then = {}
			for line in plan:
				goal = target(line, employees.get(line["login"]), site_profiles)
				then[users[line["login"]].name] = {**goal, "limits": as_rows(goal["limits"])}
		now = {login: standing(frappe, login) for login in then}
		on = frappe.get_all("User", filters={"enabled": 1, "user_type": "System User"}, pluck="name")
		held = {login: frappe.get_all("Has Role", filters={"parenttype": "User", "parent": login}, pluck="role") for login in on}
		left = administrators_left(held, {login: goal["roles"] for login, goal in then.items()})
		if not left:
			say(f"REFUSED: nobody but Administrator would hold {ADMIN}")
			return 1
		for login, goal in then.items():
			show(login, now[login], goal, rules_of)
		say(f"\nAfter it {len(left)} logins administer the site: {', '.join(left)}")
		if not apply:
			say("Nothing was written.")
			return 0
		if keep:
			with open(keep, "x", encoding="utf-8") as f:
				json.dump(now, f, indent=1)
			say(f"How everybody stood is kept in {keep}")
		for login, goal in then.items():
			put(frappe, login, goal)
		# Read back what stands there: an app may add or take a role while a login is saved.
		other = [f"{login}: {sorted(set(standing(frappe, login)['roles']) ^ set(goal['roles']))}" for login, goal in then.items() if standing(frappe, login)["roles"] != sorted(goal["roles"])]
		frappe.db.commit()
		say(f"Done for {len(then)} logins." + (" Roles that ERPNext itself added or took: " + "; ".join(other) if other else ""))
		return 0
	except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
		say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}. Nothing from this run was kept.")
		return 1
	finally:
		frappe.db.rollback()
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
