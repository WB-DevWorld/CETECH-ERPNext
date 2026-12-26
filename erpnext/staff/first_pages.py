"""The first page a person meets after signing in: a role's Home Page set to the page that lists their work.

What was seen (practice system, 26 Dec 2026, six logins signing in through a browser by typing name and
password): the buyer, the head of buying, the storekeeper, accounts, sales and the cashier all land on the
Desktop, a page of app tiles and nothing else. None is told there what waits for them. The page that does
tell them, the store app's "Orders and Shops" (`/desk/store-home`), is two presses away behind a tile
whose title is cut short, and ERPNext's own tile leads to "Home" under Setup, which is not a place to
work from. `README.md` beside this file has the table.

The rule, read in Frappe 16.60 (`frappe/auth.py`, `set_user_info`; `frappe/website/utils.py`,
`get_home_page`; the sign-in page's own script). After a sign-in with name and password a person who
works at the desk is sent to the first of these that says something:

  1. the address named in the sign-in link (`redirect-to`);
  2. what an app says at that moment for this one person. The PIM does: a login whose Default App is the
     PIM goes to the PIM's first page (`cetech_pim/permissions.py`);
  3. the person's own Default Workspace (User form);
  4. the Home Page of a role the person holds (Role form, field Home Page): the first such role found;
  5. Portal Settings' Default Portal Home, which another app may have set for the whole site (Helpdesk
     does);
  6. an app's hook for the site's home page, then Website Settings' Home Page;
  7. the Desktop.

A desk user's Default App is not looked at by this kind of sign-in. A new ERPNext site sets none of 3 to
6, which is why everybody lands on 7. This script sets 4, and nothing else.

What it sets: for each role below, the Home Page `/desk/store-home`, the page that shows each person
what waits for them. Sales User, Sales Manager, Purchase User, Purchase Manager, Stock User and Stock
Manager are the roles of ERPNext that the page is open to. From the store app's release after 0.32.0 it is also open to
Accounts User and Accounts Manager, and shows them the payments to book, but only where a shop's
connection has Make Payment Entries ticked: without that tick the page tells an accounts login that it
may not open the store app. So the two accounts roles are set only on a site whose page is open to
them and where such a tick exists; anywhere else they are listed and left.

Till staff: the role CETECH POS Cashier (the store app's `tills.py` names it; the CETECH sites have it)
gets the till itself, `/desk/point-of-sale`. A cashier's work is the till, and "Orders and Shops" does
not let that role in. It is set only where the site has the role and the till's page is open to it; a
site without the role is told so in one plain line, which is not a difference. Read the dry run before
applying: on a site where a manager or a tester also holds the cashier's role, that person is listed
below with the page they would meet.

  --also "Role=/desk/page,Role=/desk/page"   more roles, or another page for one of the defaults. A till
                                             role under another name: "Till Staff=/desk/point-of-sale"
  --only "Role A,Role B"                     these roles only
  --replace                                  a Home Page that a person set differently is replaced. Without
                                             it, such a role is listed and left
  --take-back                                the way back: the Home Page is emptied on each role where it
                                             is the page this script sets. Anything else is left

A role is listed and left, and the run goes on, when:
  - the site has no such role, or it is switched off, or its holders do not work at the desk;
  - the site has no such page (a site without the store app has no `store-home`);
  - the page is not open to the role: its holders would land on a page that refuses them. Up to
    store app 0.32.0 "Orders and Shops" is not open to Accounts User or Accounts Manager;
  - the page has nothing for the role on this site: for the two accounts roles, no shop's connection
    has Make Payment Entries ticked;
  - a person set another Home Page (without --replace).
A role that every signed-in person holds (All, Desk User, Guest, Administrator) is refused outright: a
page there would be everybody's.

After the roles, the run says where the people of the site would land once it is applied: how many on
each page, how many are sent by their own Default Workspace or by the PIM, and which sets of roles still
lead to the Desktop. A person whose roles lead to two different pages is listed by login for a person to
sort out, with the page they would meet as the site reads their roles today and the role that leads
there. ERPNext takes the first of a person's roles that has a Home Page, in the order in which the
database happens to return the roles: that order is nobody's decision and is not to be relied on. Give
such a person a Default Workspace of their own, or one of the roles only.

What this does not reach: a sign-in with AccessLobby. The store app sends that person to the Desktop
whatever a role or the PIM says (`cetech_commerce_bridge/signin/pages.py`); that is the store app's to
change. And the page itself: what "Orders and Shops" shows a buyer or a storekeeper is the store app's.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/first_pages.py <site>                # dry run: reads only
        ../env/bin/python /path/to/first_pages.py <site> --apply
        ../env/bin/python /path/to/first_pages.py <site> --take-back --apply

It makes no record and removes none: it writes one field of the roles named. A second run changes
nothing. With --apply it writes in one go: if a role fails, nothing is kept. People who are signed in are
not moved; the page is where they arrive the next time they sign in. Exit codes: 0 finished; 1 refused
or failed, nothing written; 2 finished with things listed for a person.
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "companies"))
from business_companies import Run, say  # noqa: E402

QUEUE = "/desk/store-home"
TILL = "/desk/point-of-sale"
# The role of till staff on the CETECH sites (the store app's `tills.CASHIER_ROLE`).
CASHIER = "CETECH POS Cashier"
# role -> the first page of its holders
PAGES = {
	"Sales User": QUEUE,
	"Sales Manager": QUEUE,
	"Purchase User": QUEUE,
	"Purchase Manager": QUEUE,
	"Stock User": QUEUE,
	"Stock Manager": QUEUE,
	"Accounts User": QUEUE,
	"Accounts Manager": QUEUE,
	CASHIER: TILL,
}
# Defaults that only the CETECH sites have. A site without such a role is told so in a plain line: it is
# not a difference for a person to look at, and it does not change how the run ends.
OWN_ROLES = (CASHIER,)
# Roles the page lets in only where it has something for them (the store app's `books_shop_payments`):
# role -> why its holders would be turned away on a site that lacks it.
ONLY_WITH_PAYMENTS = ("Accounts User", "Accounts Manager")
NO_PAYMENTS = "no shop's connection has Make Payment Entries ticked, so Orders and Shops would tell its holders that their login may not open the store app"
# A page of the desk, named by its own name: /desk/<name of the Page>.
PATH = re.compile(r"^/desk/([A-Za-z0-9][A-Za-z0-9_-]*)$")
# Roles that every signed-in person holds (Frappe gives them by itself), and the two nobody is given.
EVERYBODY = ("All", "Desk User", "Guest", "Administrator")
# Apps that send their own people to their own page at sign-in, before a role is looked at: the app as
# the User form's Default App names it -> the words for the run. Read in cetech_pim/permissions.py.
OWN_FIRST_PAGE = {"cetech_pim": "the PIM's first page"}
DESKTOP = "the Desktop"


# ---------------------------------------------------------------- decisions (no database)


def names(text):
	"""'A, B,,A' -> ['A', 'B']: the names of a list typed with commas, each once, in the order typed."""
	out = []
	for name in (text or "").split(","):
		name = name.strip()
		if name and name not in out:
			out.append(name)
	return out


def same(one, other):
	"""Two addresses are the same page when they differ only in the strokes and spaces around them."""
	return (one or "").strip().strip("/") == (other or "").strip().strip("/")


def page_of(path):
	"""'/desk/store-home' -> 'store-home'; None for anything that is not a page of the desk."""
	found = PATH.match((path or "").strip())
	return found.group(1) if found else None


def read_pairs(text):
	"""'Role=/desk/page, Role=/desk/page' -> {role: path}. Refuses the whole option, with every fault named."""
	out, problems = {}, []
	for pair in names(text):
		role, sign, path = (part.strip() for part in pair.partition("="))
		if not sign or not role:
			problems.append(f'"{pair}" is not Role=/desk/page')
		elif role in EVERYBODY:
			problems.append(f"{role} is held by everybody: a page there would be everybody's")
		elif not page_of(path):
			problems.append(f'"{path}" for {role} is not a page of the desk (/desk/name-of-the-page)')
		elif role in out and not same(out[role], path):
			problems.append(f"{role} is given two pages")
		else:
			out[role] = path
	if problems:
		raise SystemExit("REFUSED: " + "; ".join(problems) + ". Nothing done")
	return out


def chosen(pairs, only):
	"""The pairs of the roles named in --only, or all of them. Refuses a name that has no page."""
	if not only:
		return dict(pairs)
	unknown = [role for role in only if role not in pairs]
	if unknown:
		raise SystemExit(f"REFUSED: --only names {', '.join(unknown)}, which this run gives no page (see --also). Nothing done")
	return {role: pairs[role] for role in only}


def needs_payments(role, wanted):
	"""Whether this role is let into this page only where a shop makes draft Payment Entries."""
	return role in ONLY_WITH_PAYMENTS and same(wanted, QUEUE)


def decide(wanted, role, admits, replace=False, lacking=""):
	"""What to do with one role.

	wanted: the address. role: None when the site has no such role, else its name, home_page, disabled
	and desk_access. admits: None when the site has no such page, else the roles the page is open to (an
	empty set: open to everybody). lacking: why the page would turn this role away on this site although
	it is open to it, or "" when it would not.
	Returns ("set", what the Home Page was before or ""), ("right", "") or ("left", why).
	"""
	if role is None:
		return "left", "the site has no such role"
	if role.get("disabled"):
		return "left", "the role is switched off"
	if not role.get("desk_access"):
		return "left", "its holders do not work at the desk"
	if admits is None:
		return "left", f"the site has no page {page_of(wanted)}"
	if admits and role["name"] not in admits:
		return "left", f"the page {page_of(wanted)} is not open to this role: its holders would land on a page that refuses them"
	if lacking:
		return "left", lacking
	now = (role.get("home_page") or "").strip()
	if same(now, wanted):
		return "right", ""
	if now and not replace:
		return "left", f"a person set the Home Page {now}; --replace would put {wanted} there"
	return "set", now


def take_back(wanted, role):
	"""The way back for one role: ("empty", ""), ("right", "") when there is nothing to take back, or ("left", why)."""
	if role is None:
		return "left", "the site has no such role"
	now = (role.get("home_page") or "").strip()
	if not now:
		return "right", ""
	if same(now, wanted):
		return "empty", ""
	return "left", f"its Home Page is {now}, which is not the page this run takes back"


def lands(roles, pages, workspace="", default_app=""):
	"""Where one person lands after signing in with name and password.

	roles: the roles the person holds; pages: {role: address} of every role that has a Home Page.
	Returns ("app", words), ("workspace", its name), ("pages", the addresses, sorted) or ("nowhere", None).
	More than one address means that nobody can say which.
	"""
	if default_app in OWN_FIRST_PAGE:
		return "app", OWN_FIRST_PAGE[default_app]
	if workspace:
		return "workspace", workspace
	found = sorted({"/" + pages[role].strip().strip("/") for role in roles if (pages.get(role) or "").strip()})
	return ("pages", found) if found else ("nowhere", None)


def meets(ordered, pages):
	"""The page a person with several pages meets: that of the first of their roles that has a Home Page.

	ordered: the person's roles in the order the site reads them (`frappe.get_roles`, which is the order
	the database returns them in). Returns (role, address), or None when no role of theirs has a page.
	"""
	for role in ordered or []:
		if (pages.get(role) or "").strip():
			return role, "/" + pages[role].strip().strip("/")
	return None


def said_plainly(role, row):
	"""Whether a role the site lacks is said in a plain line: a default that only the CETECH sites have."""
	return row is None and role in OWN_ROLES


def in_short(roles, most=5):
	"""The roles of one person in a line: all of up to five, else the first five and how many more."""
	roles = sorted(roles)
	if not roles:
		return "no role"
	if len(roles) <= most:
		return ", ".join(roles)
	return f"{', '.join(roles[:most])} and {len(roles) - most} more"


def count_up(people, pages, elsewhere=DESKTOP):
	"""people: [{"name", "roles", "workspace", "default_app", "ordered"}]. Returns (lines to say, [(login, why)] for a person).

	"ordered", where given, is the person's roles in the order the site reads them: a person whose roles
	lead to two pages is then told which of them they would meet today."""
	on_page, by_app, own_workspace, nowhere, two = {}, {}, 0, {}, []
	for person in people:
		kind, value = lands(person["roles"], pages, person.get("workspace"), person.get("default_app"))
		if kind == "app":
			by_app[value] = by_app.get(value, 0) + 1
		elif kind == "workspace":
			own_workspace += 1
		elif kind == "nowhere":
			held = in_short(person["roles"])
			nowhere[held] = nowhere.get(held, 0) + 1
		elif len(value) > 1:
			first = meets(person.get("ordered"), pages)
			if first:
				met = f"as the site reads this person's roles today they meet {first[1]}, through the role {first[0]}; that order is the database's own and may change"
			else:
				met = "which of them ERPNext takes is not settled"
			two.append((person["name"], f"holds roles that lead to {' and '.join(value)}: {met}"))
		else:
			on_page[value[0]] = on_page.get(value[0], 0) + 1
	lines = [f"{count} land on {page}" for page, count in sorted(on_page.items())]
	lines += [f"{count} are sent to {words} by their Default App" for words, count in sorted(by_app.items())]
	if own_workspace:
		lines.append(f"{own_workspace} have a Default Workspace of their own, which comes before a role's page")
	for held, count in sorted(nowhere.items()):
		lines.append(f"{count} still land on {elsewhere}: no role of theirs has a Home Page ({held})")
	return lines, two


# ---------------------------------------------------------------- the site


def parse(argv):
	"""Returns (site, apply, replace, back, {role: path})."""
	opts = {"--also": "", "--only": ""}
	flags = {"--apply": False, "--replace": False, "--take-back": False}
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
	if flags["--replace"] and flags["--take-back"]:
		raise SystemExit("REFUSED: --replace and --take-back do not go together. Nothing done")
	pairs = chosen({**PAGES, **read_pairs(opts["--also"])}, names(opts["--only"]))
	return site, flags["--apply"], flags["--replace"], flags["--take-back"], pairs


def roles_of_the_site(frappe, wanted):
	rows = frappe.get_all("Role", filters={"name": ["in", list(wanted)]}, fields=["name", "home_page", "disabled", "desk_access"])
	return {row.name: row for row in rows}


def open_to(frappe, page):
	"""The roles a page is open to, as Frappe reads them when it serves the page; None when there is no such page."""
	if not page or not frappe.db.exists("Page", page):
		return None
	roles = set(frappe.get_all("Has Role", filters={"parent": page, "parenttype": "Page"}, pluck="role"))
	custom = frappe.db.get_value("Custom Role", {"page": page}, "name")
	if custom:
		roles |= set(frappe.get_all("Has Role", filters={"parent": custom, "parenttype": "Custom Role"}, pluck="role"))
	return roles


def lacking(frappe, role, path):
	"""Why the page would turn this role away on this site although it is open to it; "" when it would not."""
	if not needs_payments(role, path):
		return ""
	connection = "Bridge Store Connection"
	if not frappe.db.exists("DocType", connection) or not frappe.db.has_column(connection, "make_payment_entries"):
		return NO_PAYMENTS
	return "" if frappe.db.exists(connection, {"make_payment_entries": 1}) else NO_PAYMENTS


def write(frappe, role, path):
	doc = frappe.get_doc("Role", role)
	doc.home_page = path
	doc.save()


def set_pages(frappe, run, pairs, replace):
	found = roles_of_the_site(frappe, pairs)
	for role, path in pairs.items():
		if said_plainly(role, found.get(role)):
			say(f"role {role}: this site has no such role; nothing to do")
			continue
		what, note = decide(path, found.get(role), open_to(frappe, page_of(path)), replace, lacking(frappe, role, path))
		if what == "right":
			run.ok(f"role {role}: Home Page {path}")
		elif what == "left":
			run.differ(f"role {role}", f"{note}; left")
		else:
			run.change(f"role {role}: Home Page {path}" + (f" (it was {note})" if note else ""))
			if run.apply:
				write(frappe, role, path)


def empty_pages(frappe, run, pairs):
	found = roles_of_the_site(frappe, pairs)
	for role, path in pairs.items():
		if said_plainly(role, found.get(role)):
			say(f"role {role}: this site has no such role; nothing to do")
			continue
		what, note = take_back(path, found.get(role))
		if what == "right":
			run.ok(f"role {role}: no Home Page")
		elif what == "left":
			run.differ(f"role {role}", f"{note}; left")
		else:
			run.change(f"role {role}: Home Page {path} emptied")
			if run.apply:
				write(frappe, role, "")


def people_of_the_site(frappe):
	"""The people who work at the desk and may sign in, with what decides their first page."""
	users = frappe.get_all(
		"User",
		filters={"enabled": 1, "user_type": "System User", "name": ["not in", ["Administrator", "Guest"]]},
		fields=["name", "default_workspace", "default_app"],
	)
	held = {}
	rows = frappe.get_all("Has Role", filters={"parenttype": "User", "role": ["not in", list(EVERYBODY)]}, fields=["parent", "role"])
	for row in rows:
		held.setdefault(row.parent, set()).add(row.role)
	return [
		{
			"name": user.name,
			"roles": held.get(user.name, set()),
			"workspace": user.default_workspace or "",
			"default_app": user.default_app or "",
			# asked only for a person who holds more than one role: the order the site reads them in
			"ordered": frappe.get_roles(user.name) if len(held.get(user.name, ())) > 1 else list(held.get(user.name, ())),
		}
		for user in users
	]


def where_people_land(frappe, run, pairs, back):
	"""Says where the people would land once this run is applied. Reads only."""
	pages = {row.name: row.home_page for row in frappe.get_all("Role", filters={"disabled": 0}, fields=["name", "home_page"]) if row.home_page}
	if not run.apply:
		# a dry run says what would be, so it counts with the pages it would set or empty
		found = roles_of_the_site(frappe, pairs)
		for role, path in pairs.items():
			if back:
				if take_back(path, found.get(role))[0] == "empty":
					pages.pop(role, None)
			elif decide(path, found.get(role), open_to(frappe, page_of(path)), run.adopt, lacking(frappe, role, path))[0] == "set":
				pages[role] = path
	portal = (frappe.db.get_single_value("Portal Settings", "default_portal_home") or "").strip()
	elsewhere = f"{portal} (Portal Settings' Default Portal Home)" if portal else DESKTOP
	people = people_of_the_site(frappe)
	lines, two = count_up(people, pages, elsewhere)
	say(f"The {len(people)} people who work at the desk, signing in with name and password{'' if run.apply else ', once this is applied'}:")
	for line in lines or ["nobody to count"]:
		say(f"  {line}")
	for login, why in two:
		run.differ(f"login {login}", f"{why}; give the person a Default Workspace or one of the roles only")


def main(argv):
	site, apply, replace, back, pairs = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	# `adopt` carries --replace to the count of a dry run
	run = Run(apply, adopt=replace)
	try:
		what = "the way back" if back else "first pages by role"
		say(f"site {site}, {what}: {'APPLY' if apply else 'DRY RUN (reading only)'}; roles: {', '.join(pairs)}")
		try:
			if back:
				empty_pages(frappe, run, pairs)
			else:
				set_pages(frappe, run, pairs, replace)
			where_people_land(frappe, run, pairs, back)
		except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
			frappe.db.rollback()
			say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}")
			say("Nothing from this run was kept.")
			return 1
		verb = "changes made" if apply else "changes would be made"
		say(f"{'Applied' if apply else 'Dry run'}: {run.changes} {verb}, {run.right} already right, {run.differs} differ.")
		if apply:
			frappe.db.commit()
			# Frappe remembers each person's first page. It forgets them when a role's Home Page is saved,
			# which is before the change is kept: forget them once more, now that it is.
			frappe.cache.delete_value("home_page")
		else:
			frappe.db.rollback()
			say("Nothing was written.")
		return 2 if run.differs else 0
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
