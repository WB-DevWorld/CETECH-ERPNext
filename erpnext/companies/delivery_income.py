"""The account a company's online delivery charges are booked to: "Delivery Income".

An online order with a delivery charge becomes a draft Sales Order only when the selling company has an
account for that charge. The store app takes it from the company's Medusa stock location
(`erpnext_delivery_account`), else from the Store Connection, when the account there belongs to the
selling company; with neither, the order waits for a person. CETECH Ghana got its account in the first
set-up (Frank's answer B13, erpnext/bridge/ghana_setup.py). This makes the same one for another company:
an income account "Delivery Income", Account Type Chargeable, beside its Default Income Account.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/delivery_income.py <site>                       # dry run
        ../env/bin/python /path/to/delivery_income.py <site> --connection <Store Connection> --apply
        ... --company "<company>" (default Consolidated Businesses)

With --connection, the account is also put on that Store Connection, as Account for Delivery Charges,
when the box is empty. A connection has one such box: with another account in it, it is listed and left,
and the account's name goes on the company's Medusa stock location instead. --replace puts it there all
the same: only when the other company sells nothing with delivery through that store.

It never renames, moves or removes anything; a second run changes nothing. With --apply it writes in
one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused or failed, nothing written;
2 finished with things listed for a person.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import Run, say  # noqa: E402

SHOP = "Consolidated Businesses"
ACCOUNT = "Delivery Income"
TYPE = "Chargeable"
CONNECTION = "Bridge Store Connection"


# ---------------------------------------------------------------- decisions (no database)


def account_problem(account):
	"""Why delivery charges can't go to this existing account, or None."""
	if account["is_group"]:
		return "is a group"
	if account["disabled"]:
		return "is switched off"
	if account["root_type"] != "Income":
		return "is not an income account"
	if account["account_type"] not in (None, "", TYPE):
		return f"has the Account Type {account['account_type']}, not {TYPE}"
	return None


def connection_step(now, wanted, replace):
	"""What to do with the connection's box: "right", "set" or "differs"."""
	if now == wanted:
		return "right"
	return "set" if not now or replace else "differs"


def parse(argv):
	opts = {"--company": SHOP, "--connection": ""}
	flags = {"--apply": False, "--replace": False}
	site = None
	it = iter(argv)
	for a in it:
		if a in flags:
			flags[a] = True
		elif a in opts:
			opts[a] = next(it, "").strip()
			if not opts[a]:
				raise SystemExit(__doc__)
		elif a.startswith("--") or site is not None:
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		else:
			site = a
	if not site:
		raise SystemExit(__doc__)
	if flags["--replace"] and not opts["--connection"]:
		raise SystemExit("--replace needs --connection")
	return site, flags["--apply"], flags["--replace"], opts["--company"], opts["--connection"]


# ---------------------------------------------------------------- steps on the site


def ensure_account(frappe, run, company):
	"""The company's Delivery Income. Returns its full name."""
	have = frappe.db.get_value(
		"Account",
		{"company": company, "account_name": ACCOUNT},
		["name", "is_group", "disabled", "root_type", "account_type"],
		as_dict=True,
	)
	if have:
		problem = account_problem(have)
		if problem:
			raise SystemExit(f"FAILED: the account {have.name} {problem}; nothing kept")
		if have.account_type:
			run.ok(f"account {have.name}")
		else:
			run.change(f"account {have.name}: Account Type {TYPE}")
			if run.apply:
				doc = frappe.get_doc("Account", have.name)
				doc.account_type = TYPE
				doc.save()
		return have.name
	income = frappe.get_cached_value("Company", company, "default_income_account")
	parent = income and frappe.db.get_value("Account", income, "parent_account")
	if not parent:
		raise SystemExit(f"FAILED: {company} has no Default Income Account to put {ACCOUNT} beside; nothing kept")
	name = f"{ACCOUNT} - {frappe.get_cached_value('Company', company, 'abbr')}"
	run.change(f"account {name}, type {TYPE}, under {parent}")
	if run.apply:
		name = (
			frappe.get_doc(
				{
					"doctype": "Account",
					"company": company,
					"account_name": ACCOUNT,
					"parent_account": parent,
					"account_type": TYPE,
					"is_group": 0,
				}
			)
			.insert()
			.name
		)
	return name


def ensure_connection(frappe, run, connection, account, replace):
	if not frappe.db.exists(CONNECTION, connection):
		raise SystemExit(f"FAILED: no Store Connection {connection} on this site; nothing kept")
	doc = frappe.get_doc(CONNECTION, connection)
	what = f"{connection}: Account for Delivery Charges"
	step = connection_step(doc.delivery_account, account, replace)
	if step == "right":
		run.ok(f"{what} is {account}")
	elif step == "differs":
		run.differ(what, f"is {doc.delivery_account}; left. Name {account} on the company's Medusa stock location, or use --replace")
	else:
		run.change(f"{what}: {doc.delivery_account or 'empty'} -> {account}")
		if run.apply:
			doc.delivery_account = account
			doc.save()


def run_all(frappe, run, company, connection, replace):
	if not frappe.db.exists("Company", company):
		raise SystemExit(f"FAILED: no company {company} on this site; nothing done")
	account = ensure_account(frappe, run, company)
	if connection:
		ensure_connection(frappe, run, connection, account, replace)


def main(argv):
	site, apply, replace, company, connection = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		say(f"site {site}, delivery charges of {company}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			run_all(frappe, run, company, connection, replace)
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
