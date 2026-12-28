"""Who works here, who can sign in, and what each login may do: a list to read, nothing else.

It answers, from the site itself: how many employees there are and with which company, department and
status; which logins have an employee behind them and which have none; which roles and Role Profiles
each login holds; which logins are kept to a company; what each login really made in the last months;
and which rules about reading and writing the site has of its own.

**It cannot change anything.** The database session is set to read only before the first question, so
MariaDB itself refuses a write. There is no `--apply`.

**What it prints is private.** It names people and their logins. The output never goes into a
repository, an issue, a pull request or a log that others read. It leaves out what the question does
not need: no pay, no bank account, no birthday, no telephone number, no address. Where a box of the
employee record is empty it says that it is empty, never what stands in the others.

Run from the bench's `sites` folder, as plain Python (never with bench console):

        ../env/bin/python /path/to/staff_audit.py <site> --part people     # people, logins, roles in use
        ../env/bin/python /path/to/staff_audit.py <site> --part rules      # the site's own permission rules
        ../env/bin/python /path/to/staff_audit.py <site>                   # both

Lines are fields separated by `|`, so that a long list stays short. Exit codes: 0 finished, 1 failed.
"""

import sys

# Boxes of an employee record that a complete record has filled. Only whether they are empty is said.
WANTED = (
	"company", "department", "designation", "branch", "reports_to", "employment_type", "date_of_joining",
	"user_id", "cell_number", "holiday_list", "leave_approver", "expense_approver",
)
# What people make, to see what somebody's work really is.
WORK = (
	"Quotation", "Sales Order", "Delivery Note", "Sales Invoice", "POS Opening Entry", "POS Closing Entry",
	"Material Request", "Request for Quotation", "Supplier Quotation", "Purchase Order", "Purchase Receipt",
	"Purchase Invoice", "Payment Entry", "Journal Entry", "Stock Entry", "Stock Reconciliation", "Item",
	"Item Price", "Pricing Rule", "Customer", "Supplier", "Lead", "CRM Lead", "HD Ticket", "Project", "Task",
	"Employee", "Attendance", "Leave Application", "Expense Claim", "Salary Slip", "PIM Product", "User",
)
# Records of HR whose number says whether that part of HR is in use.
HR = (
	"Employee", "Attendance", "Employee Checkin", "Leave Application", "Leave Allocation", "Leave Type",
	"Holiday List", "Holiday List Assignment", "Shift Type", "Shift Assignment", "Expense Claim",
	"Salary Structure", "Salary Structure Assignment", "Salary Slip", "Payroll Entry", "Appraisal",
	"Job Opening", "Job Applicant", "Employee Onboarding Template", "Employee Onboarding",
	"Employee Separation Template", "Employee Separation", "Employee Transfer", "Employee Grade",
)
RIGHTS = (
	("select", "S"), ("read", "r"), ("write", "w"), ("create", "c"), ("delete", "d"), ("submit", "s"),
	("cancel", "x"), ("amend", "a"), ("report", "R"), ("export", "e"), ("import", "i"), ("share", "h"),
	("print", "p"), ("email", "m"),
)  # fmt: skip


def say(text=""):
	print(text, flush=True)


# ---------------------------------------------------------------- decisions (no database)


def letters(rule):
	"""The rights of one rule as letters: 'rwc'. A rule for one's own records only ends in '*'."""
	return "".join(sign for right, sign in RIGHTS if rule.get(right)) + ("*" if rule.get("if_owner") else "")


def line(*fields):
	"""Fields on one line. A `|` or a line break inside a field would move the others."""
	return "|".join(" ".join(str("" if f is None else f).replace("|", "/").split()) for f in fields)


def empty(row, wanted=WANTED):
	return [box for box in wanted if box in row and not row.get(box)]


def in_sets(people):
	"""{person: roles} -> ({'S1': roles}, {person: 'S1'}): each different set of roles named once."""
	named, of = {}, {}
	for person in sorted(people, key=lambda p: (-len(people[p]), p)):
		roles = tuple(sorted(people[person]))
		if roles not in named:
			named[roles] = f"S{len(named) + 1}"
		of[person] = named[roles]
	return {name: roles for roles, name in named.items()}, of


def doubles(rows, key):
	"""Rows that share a value, for finding one person twice: {value: [names]}."""
	found = {}
	for row in rows:
		value = " ".join(str(row.get(key) or "").lower().split())
		if value:
			found.setdefault(value, []).append(row["name"])
	return {value: names for value, names in found.items() if len(names) > 1}


# ---------------------------------------------------------------- reading


def part(title, rows, head=None):
	say(f"\n## {title} ({len(rows)})")
	if head:
		say("# " + head)
	for row in rows:
		say(row)


class Site:
	def __init__(self, frappe):
		self.frappe, self.db = frappe, frappe.db

	def has(self, doctype):
		return self.db.table_exists(doctype)

	def rows(self, doctype, fields, **filters):
		"""Rows of a kind of record; a box this version does not have is left out."""
		if not self.has(doctype):
			return []
		columns = set(self.db.get_table_columns(doctype))
		return self.frappe.get_all(
			doctype, fields=[f for f in fields if f in columns], filters=filters, order_by="name", limit=0
		)

	def number(self, doctype, **filters):
		return self.db.count(doctype, filters) if self.has(doctype) else "-"


def people(site):
	frappe = site.frappe
	part("Apps", [line(app, getattr(frappe.get_module(app), "__version__", "")) for app in frappe.get_installed_apps()])
	part(
		"Companies",
		[line(c.name, c.abbr, c.parent_company, c.is_group, c.default_holiday_list) for c in site.rows("Company", ["name", "abbr", "parent_company", "is_group", "default_holiday_list"])],
		"name|abbr|parent|group|holiday list",
	)

	staff = site.rows("Employee", ["name", "employee_name", "status", "gender", "relieving_date", "create_user_permission", "personal_email", "company_email", "grade", *WANTED])
	part(
		"Employees",
		[
			line(e.name, e.employee_name, e.status, e.company, e.department, e.designation, e.branch, e.reports_to, e.employment_type, e.date_of_joining, e.relieving_date, e.user_id, e.create_user_permission, e.get("leave_approver"), e.get("expense_approver"), "empty: " + ",".join(empty(e)))
			for e in staff
		],
		"id|name|status|company|department|designation|branch|reports to|type|joined|left|login|kept to company|leave approver|expense approver|empty boxes",
	)
	for key in ("employee_name", "user_id", "cell_number", "personal_email", "company_email"):
		found = doubles(staff, key)
		part(f"Employees with the same {key}", [line(", ".join(names)) for names in found.values()])

	for doctype, fields in (
		("Department", ["name", "company", "parent_department", "is_group", "disabled"]),
		("Department Approver", ["parent", "parentfield", "approver"]),
		("Designation", ["name"]),
		("Branch", ["name"]),
		("Employment Type", ["name"]),
		("Employee Group", ["name"]),
	):
		part(doctype, [line(*(row.get(f) for f in fields)) for row in site.rows(doctype, fields)], "|".join(fields))
	part("HR records", [line(d, site.number(d)) for d in HR if site.has(d)])

	users = site.rows("User", ["name", "full_name", "enabled", "user_type", "creation", "last_login", "last_active", "role_profile_name", "module_profile", "default_app", "default_workspace", "api_key", "simultaneous_sessions"])
	desk = [u for u in users if u.user_type == "System User"]
	held, profiles, kept = {}, {}, {}
	for row in site.rows("Has Role", ["parent", "parenttype", "role"], parenttype="User"):
		held.setdefault(row.parent, set()).add(row.role)
	for row in site.rows("User Role Profile", ["parent", "role_profile"]):
		profiles.setdefault(row.parent, []).append(row.role_profile)
	for row in site.rows("Block Module", ["parent", "parenttype", "module"], parenttype="User"):
		kept[row.parent] = kept.get(row.parent, 0) + 1
	employee_of = {e.user_id: e for e in staff if e.user_id}
	sets, of = in_sets({u.name: held.get(u.name, set()) for u in desk})
	part("Logins by kind", [line(kind, on, len([u for u in users if u.user_type == kind and u.enabled == on])) for kind in sorted({u.user_type or "" for u in users}) for on in (1, 0)], "kind|enabled|number")
	part(
		"Desk logins",
		[
			line(u.name, u.full_name, u.enabled, str(u.creation)[:10], str(u.last_login or "")[:16], str(u.last_active or "")[:16], of[u.name], len(held.get(u.name, ())), "+".join(profiles.get(u.name, [])) or u.role_profile_name, u.module_profile, kept.get(u.name, 0), "key" if u.api_key else "", (employee_of.get(u.name) or {}).get("name"), (employee_of.get(u.name) or {}).get("status"), u.default_app, u.default_workspace)
			for u in desk
		],
		"login|name|enabled|made|last sign-in|last seen|set of roles|roles|role profiles|module profile|modules hidden|API key|employee|employee status|default app|default workspace",
	)
	part("Sets of roles", [line(name, len(roles), ", ".join(roles)) for name, roles in sets.items()])
	part("Website logins that hold a role", [line(u.name, u.enabled, ", ".join(sorted(held[u.name]))) for u in users if u.user_type != "System User" and held.get(u.name)])
	found = doubles(users, "full_name")
	part("Logins with the same name", [", ".join(names) for names in found.values()])

	part("User Permissions", [line(p.user, p.allow, p.for_value, p.is_default, p.apply_to_all_doctypes, p.applicable_for) for p in site.rows("User Permission", ["user", "allow", "for_value", "is_default", "apply_to_all_doctypes", "applicable_for"])], "login|kind|value|default|everywhere|only for")
	roles = site.rows("Role", ["name", "disabled", "is_custom", "desk_access", "home_page", "two_factor_auth"])
	on = {u.name for u in desk if u.enabled}
	part("Roles", [line(r.name, r.disabled, r.is_custom, r.desk_access, len([p for p in on if r.name in held.get(p, ())]), r.home_page) for r in roles], "role|off|made here|desk|enabled desk logins that hold it|first page")
	inside = {}
	for row in site.rows("Has Role", ["parent", "parenttype", "role"], parenttype="Role Profile"):
		inside.setdefault(row.parent, []).append(row.role)
	part("Role Profiles", [line(p.name, len([u for u in profiles if p.name in profiles[u]]), ", ".join(sorted(inside.get(p.name, [])))) for p in site.rows("Role Profile", ["name"])], "profile|logins|roles")
	part("Module Profiles", [p.name for p in site.rows("Module Profile", ["name"])])

	part("Who is on a till", [line(p.parent, p.user, p.default) for p in site.rows("POS Profile User", ["parent", "user", "default"])], "till|login|default")
	part("Tills", [line(p.name, p.company, p.disabled, p.warehouse) for p in site.rows("POS Profile", ["name", "company", "disabled", "warehouse"])])
	part("Warehouses by company", [line(w.company, w.name, w.is_group, w.disabled) for w in site.rows("Warehouse", ["name", "company", "is_group", "disabled"])])
	since = frappe.utils.add_days(frappe.utils.today(), -120)
	work = []
	for doctype in WORK:
		if not site.has(doctype):
			continue
		made = site.db.sql(f"select owner, count(*), max(date(creation)) from `tab{doctype}` where creation >= %s group by owner", since)
		work += [line(doctype, owner, number, last) for owner, number, last in made]
	part("Made in the last 120 days", work, "record|login|number|last")
	part("Shared one by one", [line(*row) for row in site.db.sql("select user, share_doctype, count(*), sum(`write`) from `tabDocShare` where share_doctype != 'User' group by user, share_doctype")], "login|record|number|may write")
	part("Permission changes kept", [line(*row) for row in site.db.sql("select ref_doctype, count(*), max(date(creation)) from `tabVersion` where ref_doctype in ('User', 'Role Profile', 'Role', 'User Permission') group by ref_doctype")] + [line("Permission Log", site.number("Permission Log"))])


def rules(site):
	frappe = site.frappe
	part("Workflows", [line(w.name, w.document_type, w.is_active) for w in site.rows("Workflow", ["name", "document_type", "is_active"])])
	part("Workflow steps", [line(t.parent, t.state, t.action, t.next_state, t.allowed, t.allow_self_approval) for t in site.rows("Workflow Transition", ["parent", "state", "action", "next_state", "allowed", "allow_self_approval"])])
	part("Authorization Rules", [line(*(r.get(f) for f in ("name", "transaction", "based_on", "company", "system_role", "approving_role", "value"))) for r in site.rows("Authorization Rule", ["name", "transaction", "based_on", "company", "system_role", "approving_role", "value"])])
	by_role = site.rows("Notification Recipient", ["parent", "receiver_by_role"])
	part("Notifications to a role", [line(r.parent, r.receiver_by_role) for r in by_role if r.receiver_by_role])
	part("Server Scripts", [line(s.name, s.script_type, s.reference_doctype, s.disabled) for s in site.rows("Server Script", ["name", "script_type", "reference_doctype", "disabled"])])
	named = {}
	for row in site.rows("Has Role", ["parent", "parenttype", "role"], parenttype="Custom Role"):
		named.setdefault(row.parent, []).append(row.role)
	part("Pages and reports with roles of the site's own", [line(c.page or c.report, "page" if c.page else "report", ", ".join(sorted(named.get(c.name, [])))) for c in site.rows("Custom Role", ["name", "page", "report"])])
	for single, boxes in (
		("System Settings", ["enable_two_factor_auth", "apply_strict_user_permissions", "session_expiry", "deny_multiple_sessions", "enable_password_policy", "minimum_password_score", "allow_consecutive_login_attempts"]),
		("HR Settings", ["emp_created_by", "leave_approver_mandatory_in_leave_application", "expense_approver_mandatory_in_expense_claim", "prevent_self_leave_approval", "prevent_self_expense_approval", "standard_working_hours"]),
		("Accounts Settings", ["role_allowed_to_over_bill", "credit_controller", "role_allowed_for_frozen_entries", "frozen_accounts_modifier"]),
		("Stock Settings", ["role_allowed_to_over_deliver_receive", "stock_auth_role", "role_allowed_to_create_edit_back_dated_transactions"]),
		("Buying Settings", ["role_to_override_stop_action", "po_required", "pr_required"]),
		("Selling Settings", ["role_to_override_stop_action"]),
	):
		have = {row[0]: row[1] for row in site.db.sql("select field, value from tabSingles where doctype = %s", single)}
		part(single, [line(box, have.get(box, "-")) for box in boxes])
	fields = ["parent", "role", "permlevel", "if_owner", *(right for right, _ in RIGHTS)]
	own = {}
	for rule in site.rows("Custom DocPerm", fields):
		own.setdefault(rule.parent, []).append(f"{rule.role}{':' + str(rule.permlevel) if rule.permlevel else ''}={letters(rule)}")
	part("Rules of the site's own", [line(parent, "; ".join(sorted(those))) for parent, those in sorted(own.items())], "record|role[:level]=rights; " + " ".join(f"{sign} {right}" for right, sign in RIGHTS) + " * own records only")


def main(argv):
	names = [a for a in argv if not a.startswith("--")]
	which = argv[argv.index("--part") + 1] if "--part" in argv[:-1] else "both"
	names = [n for n in names if n != which] if "--part" in argv else names
	if len(names) != 1 or which not in ("people", "rules", "both"):
		say("How to run: staff_audit.py <site> [--part people|rules]")
		return 1
	import frappe

	frappe.init(site=names[0], sites_path=".")
	frappe.connect()
	try:
		frappe.db.commit()
		frappe.db.sql("set session transaction read only")
		frappe.db.sql("start transaction read only")
		frappe.set_user("Administrator")
		say(f"PRIVATE: names people. Site {names[0]}, read {frappe.utils.now()} ({frappe.utils.get_system_timezone()}). Nothing is written.")
		site = Site(frappe)
		if which in ("people", "both"):
			people(site)
		if which in ("rules", "both"):
			rules(site)
		say("\nEND")
		return 0
	except Exception as exc:  # noqa: BLE001 - say what failed; there is nothing to undo
		say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}")
		return 1
	finally:
		frappe.db.rollback()
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
