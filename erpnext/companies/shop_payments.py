"""Where online payments land in the books: Mobile Money another company collects, and Paystack.

Frank, 23 Dec 2026, with the accountant's yes: at launch, customers who pay by manual Mobile Money pay
into an account held by a sister company, which only collects the money for the shop. The sale stays in
the shop's books. The shop has one account, "Mobile Money held by <who>": each payment staff confirm
raises it, and each weekly transfer to the shop lowers it, so its balance is what is still owed.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/shop_payments.py <site> --held-by "<short name>"            # dry run
        ../env/bin/python /path/to/shop_payments.py <site> --held-by "<short name>" --apply
        ... --connection <Store Connection> --paystack-for "<company>,<company>"

What it makes, when missing (it never renames, moves or removes anything; a second run changes nothing):
  1. the shop's account "Mobile Money held by <short name>", type Bank, in the group of the shop's
     "Paystack Clearing";
  2. the Mode of Payment "MoMo (manual)", with that account for the shop;
  3. with --connection: on that Store Connection, under Accounts for Payment Methods, "Momo" (Medusa's
     `pp_momo_momo`) into that account, and "Paystack" into the Paystack Clearing account of each
     company of --paystack-for (one line a company). A line there with another account is left, and
     listed. Needs the store app with this list.

It switches nothing on: "Make Draft Payment Entries for Paid Orders" is only reported.

Options: --shop "<company>" (default Consolidated Businesses).

Each week: when the collecting company has sent the money, a Payment Entry (Internal Transfer) in the
shop from this account to the shop's bank account, for the full amount; fees are the shop's cost. The
collecting company books the money as owed to the shop, never as its own sales.

With --apply it writes in one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused
or failed, nothing written; 2 finished with things listed for a person.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import Run, say  # noqa: E402

SHOP = "Consolidated Businesses"
PAYSTACK_ACCOUNT = "Paystack Clearing"
MODE = "MoMo (manual)"
MOMO, PAYSTACK = "Momo", "Paystack"
CONNECTION = "Bridge Store Connection"


# ---------------------------------------------------------------- decisions (no database)


def row_plan(have, wanted):
	"""have: [(method, account, company of the account)] on the connection; wanted: the same, for the
	lines to be there. Returns (add, right, differs): a method is listed once for each company."""
	add, right, differs = [], [], []
	there = {(method.strip().lower(), company): account for method, account, company in have}
	for method, account, company in wanted:
		now = there.get((method.lower(), company))
		if now is None:
			add.append((method, account, company))
		elif now == account:
			right.append((method, account, company))
		else:
			differs.append((method, company, now))
	return add, right, differs


def parse(argv):
	opts = {"--held-by": "", "--shop": SHOP, "--connection": "", "--paystack-for": ""}
	site, apply = None, False
	it = iter(argv)
	for a in it:
		if a == "--apply":
			apply = True
		elif a in opts:
			opts[a] = next(it, "").strip()
		elif a.startswith("--") or site is not None:
			raise SystemExit(f"unknown option {a}\n{__doc__}")
		else:
			site = a
	if not site or not opts["--held-by"] or not opts["--shop"]:
		raise SystemExit(__doc__)
	paystack = [c.strip() for c in opts["--paystack-for"].split(",") if c.strip()]
	if paystack and not opts["--connection"]:
		raise SystemExit("--paystack-for needs --connection")
	return site, apply, opts["--shop"], opts["--held-by"], opts["--connection"], paystack


# ---------------------------------------------------------------- steps on the site


def paystack_account(frappe, company):
	return frappe.db.get_value(
		"Account",
		{"company": company, "account_name": PAYSTACK_ACCOUNT, "is_group": 0, "disabled": 0},
		["name", "parent_account", "account_currency"],
		as_dict=True,
	)


def ensure_account(frappe, run, shop, held_by):
	"""The shop's account for the money the other company holds. Returns its full name."""
	title = f"Mobile Money held by {held_by}"
	have = frappe.db.get_value(
		"Account",
		{"company": shop, "account_name": title},
		["name", "is_group", "disabled", "account_type"],
		as_dict=True,
	)
	if have:
		if have.is_group or have.disabled or have.account_type != "Bank":
			raise SystemExit(f"FAILED: the account {have.name} is a group, disabled or not of type Bank; nothing kept")
		run.ok(f"account {have.name}")
		return have.name
	beside = paystack_account(frappe, shop)
	if not beside:
		raise SystemExit(f"FAILED: {shop} has no {PAYSTACK_ACCOUNT} account to put it beside; nothing kept")
	name = f"{title} - {frappe.db.get_value('Company', shop, 'abbr')}"
	run.change(f"account {name}, type Bank, under {beside.parent_account}")
	if run.apply:
		doc = frappe.get_doc(
			{
				"doctype": "Account",
				"company": shop,
				"account_name": title,
				"parent_account": beside.parent_account,
				"account_type": "Bank",
				"account_currency": beside.account_currency,
				"is_group": 0,
			}
		).insert()
		name = doc.name
	return name


def ensure_mode(frappe, run, shop, account):
	if not frappe.db.exists("Mode of Payment", MODE):
		run.change(f"Mode of Payment {MODE}, into {account}")
		if run.apply:
			frappe.get_doc(
				{
					"doctype": "Mode of Payment",
					"mode_of_payment": MODE,
					"type": "Bank",
					"enabled": 1,
					"accounts": [{"company": shop, "default_account": account}],
				}
			).insert()
		return
	doc = frappe.get_doc("Mode of Payment", MODE)
	row = next((r for r in doc.accounts if r.company == shop), None)
	if row and row.default_account == account:
		run.ok(f"Mode of Payment {MODE}")
	elif row and row.default_account:
		run.differ(f"Mode of Payment {MODE}", f"goes into {row.default_account} for {shop}; left")
	else:
		run.change(f"Mode of Payment {MODE}: into {account} for {shop}")
		if run.apply:
			(row or doc.append("accounts", {"company": shop})).default_account = account
			doc.save()


def ensure_lines(frappe, run, shop, connection, momo, companies):
	if not frappe.db.exists(CONNECTION, connection):
		raise SystemExit(f"FAILED: no Store Connection {connection} on this site; nothing kept")
	wanted = [(MOMO, momo, shop)]
	for company in companies:
		account = paystack_account(frappe, company)
		if not account:
			raise SystemExit(f"FAILED: {company} has no {PAYSTACK_ACCOUNT} account; nothing kept")
		wanted.append((PAYSTACK, account.name, company))
	doc = frappe.get_doc(CONNECTION, connection)
	have = [
		(r.payment_method, r.account, frappe.db.get_value("Account", r.account, "company"))
		for r in doc.payment_accounts
	]
	add, right, differs = row_plan(have, wanted)
	for method, account, _company in right:
		run.ok(f"{connection}: {method} into {account}")
	for method, company, now in differs:
		run.differ(f"{connection}: {method} for {company}", f"goes into {now}; left")
	modes = {MOMO: MODE}
	for method, account, _company in add:
		run.change(f"{connection}: {method} into {account}")
		mode = modes.get(method) or (method if frappe.db.exists("Mode of Payment", method) else None)
		doc.append("payment_accounts", {"payment_method": method, "account": account, "mode_of_payment": mode})
	if add and run.apply:
		doc.save()
	on = "on" if doc.make_payment_entries else "off"
	say(f"{connection}: Make Draft Payment Entries for Paid Orders is {on} (not changed here).")


def run_all(frappe, run, shop, held_by, connection, companies):
	if not frappe.db.exists("Company", shop):
		raise SystemExit(f"FAILED: no company {shop} on this site; nothing done")
	account = ensure_account(frappe, run, shop, held_by)
	ensure_mode(frappe, run, shop, account)
	if connection:
		ensure_lines(frappe, run, shop, connection, account, companies)


def main(argv):
	site, apply, shop, held_by, connection, companies = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(apply)
	try:
		say(f"site {site}, payments of {shop}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
		try:
			run_all(frappe, run, shop, held_by, connection, companies)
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
