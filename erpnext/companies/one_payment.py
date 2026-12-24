"""One payment for goods of two companies: the accounts, the store app's lines, and the weekly pay-over.

Frank, 24 Dec 2026: a customer pays once for a basket with goods of two companies, into the shop's
account; the shop then owes the other seller its share. The store app books each order (its
docs/MEDUSA.md, "One payment for several companies"). Two accounts show the same figure, one in each
company's books: what the shop received for the seller and has not sent over yet.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

	../env/bin/python /path/to/one_payment.py <site> --seller "<company>"                 # dry run
	../env/bin/python /path/to/one_payment.py <site> --seller "<company>" --apply
	... --connection <Store Connection> --channel <sc_...>     # also the line on the store app
	... --pay-over [--to 2027-01-10] [--apply]                 # the weekly drafts, nothing else

Setting up makes, when missing (it never renames, moves or removes anything; a second run changes nothing):
  1. in the seller, the account "Online payments held by <shop>", type Bank, beside its "Paystack
     Clearing" account, or beside its default bank account;
  2. in the shop, the account "Owed to <seller> for online sales", under Current Liabilities;
  3. with --connection and --channel: the seller's line under One Payment for Several Companies. Needs
     the store app with that table, and Make Draft Payment Entries ticked there: this script never
     ticks it. From then on such payments no longer wait for a person.

--pay-over reads both accounts up to the day given. When they agree it makes, with --apply, two drafts of
that amount: in the shop a Journal Entry, from its bank account, against what is owed; in the seller a
Payment Entry (Internal Transfer) from the money held for it to its bank account. A person sends the
money, puts the bank's reference on both and submits them. It makes none, and lists why, when the two
books differ (usually one of an order's two drafts is not submitted yet) or a pay-over is still a draft.

Options: --shop "<company>" (default Consolidated Businesses); --pay-from "<account>"; --receive-in
"<account>" (default: each company's default bank account, else its cash account).

With --apply it writes in one go: if a step fails, nothing is kept. Exit codes: 0 finished; 1 refused
or failed, nothing written; 2 finished with things listed for a person.
"""

import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from business_companies import Run, say  # noqa: E402
from settlement import account_of, money  # noqa: E402

SHOP = "Consolidated Businesses"
CONNECTION = "Bridge Store Connection"
PAYSTACK_ACCOUNT = "Paystack Clearing"
LIABILITIES = "Current Liabilities"
VALUES = ("--seller", "--shop", "--connection", "--channel", "--to", "--pay-from", "--receive-in")


# ---------------------------------------------------------------- decisions (no database)


def pay_over_plan(owed, held, waiting):
	"""(amount to send over, None), or (0, why not). owed: what the shop's books say; held: the seller's."""
	owed, held = money(owed), money(held)
	if waiting:
		return 0, f"an earlier pay-over is still a draft: {', '.join(waiting)}. Submit or delete it first"
	if owed != held:
		return 0, (
			f"the books differ: the shop owes {owed}, the seller has {held} held for it. "
			"Look for an order with one of its two drafts not submitted"
		)
	if owed < 0:
		return 0, f"the seller owes the shop {-owed}; it nets against the next payments"
	return owed, None


def line_plan(have, wanted):
	"""have: the lines on the connection; wanted: one line. 'add', 'right' or 'differs'."""
	for line in have:
		if (line["medusa_sales_channel"], line["company"]) == (wanted["medusa_sales_channel"], wanted["company"]):
			return "right" if all(line[key] == wanted[key] for key in wanted) else "differs"
	return "add"


def parse(argv):
	o = dict.fromkeys(VALUES, "")
	o.update({"--shop": SHOP, "apply": False, "pay_over": False})
	sites = []
	it = iter(argv)
	for a in it:
		if a == "--apply":
			o["apply"] = True
		elif a == "--pay-over":
			o["pay_over"] = True
		elif a in VALUES:
			o[a] = next(it, "").strip()
			if not o[a]:
				raise SystemExit(f"{a} needs a value")
		elif a.startswith("--"):
			raise SystemExit(f"unknown option {a}")
		else:
			sites.append(a)
	if len(sites) != 1 or not o["--seller"]:
		raise SystemExit(__doc__)
	if o["--seller"] == o["--shop"]:
		raise SystemExit("the shop cannot owe itself: --seller is the other company")
	if bool(o["--connection"]) != bool(o["--channel"]):
		raise SystemExit("--connection and --channel go together")
	if o["pay_over"] and o["--connection"]:
		raise SystemExit("--pay-over makes the weekly drafts only: leave --connection out")
	if not o["pay_over"] and (o["--to"] or o["--pay-from"] or o["--receive-in"]):
		raise SystemExit("--to, --pay-from and --receive-in are for --pay-over")
	try:
		o["--to"] = date.fromisoformat(o["--to"]) if o["--to"] else date.today()
	except ValueError as error:
		raise SystemExit("--to takes a day like 2027-01-10") from error
	return sites[0], o


def titles(shop, seller):
	return f"Online payments held by {shop}", f"Owed to {seller} for online sales"


# ---------------------------------------------------------------- steps on the site


def find(frappe, company, title):
	return frappe.db.get_value(
		"Account",
		{"company": company, "account_name": title},
		["name", "is_group", "disabled", "account_type", "root_type"],
		as_dict=True,
	)


def ensure_account(frappe, run, company, title, root, kind, parent):
	have = find(frappe, company, title)
	if have:
		if have.is_group or have.disabled or have.root_type != root or (have.account_type or "") != kind:
			raise SystemExit(f"FAILED: the account {have.name} is a group, disabled or of another type; nothing kept")
		run.ok(f"account {have.name}")
		return have.name
	if not parent:
		raise SystemExit(f"FAILED: {company} has no group account to put {title} in; nothing kept")
	name = f"{title} - {frappe.db.get_value('Company', company, 'abbr')}"
	run.change(f"account {name}, under {parent}")
	if run.apply:
		values = {"company": company, "account_name": title, "parent_account": parent, "account_type": kind}
		name = frappe.get_doc({"doctype": "Account", **values}).insert().name
	return name


def bank_group(frappe, company):
	parent = frappe.db.get_value(
		"Account", {"company": company, "account_name": PAYSTACK_ACCOUNT, "is_group": 0}, "parent_account"
	)
	bank = frappe.db.get_value("Company", company, "default_bank_account")
	return (
		parent
		or (bank and frappe.db.get_value("Account", bank, "parent_account"))
		or frappe.db.get_value("Account", {"company": company, "account_type": "Bank", "is_group": 1})
	)


def liability_group(frappe, company):
	return frappe.db.get_value(
		"Account", {"company": company, "account_name": LIABILITIES, "root_type": "Liability", "is_group": 1}
	)


def ensure_line(frappe, run, o, held, owed):
	name = o["--connection"]
	if not frappe.db.exists(CONNECTION, name):
		raise SystemExit(f"FAILED: no Store Connection {name} on this site; nothing kept")
	if not frappe.get_meta(CONNECTION).has_field("shared_payments"):
		raise SystemExit("FAILED: the store app on this site has no One Payment for Several Companies yet; nothing kept")
	doc = frappe.get_doc(CONNECTION, name)
	wanted = {
		"medusa_sales_channel": o["--channel"],
		"collecting_company": o["--shop"],
		"company": o["--seller"],
		"held_account": held,
		"owed_account": owed,
	}
	text = f"{name}: {o['--shop']} is paid for {o['--seller']} in {o['--channel']}"
	plan = line_plan([{key: row.get(key) for key in wanted} for row in doc.shared_payments], wanted)
	if plan == "right":
		return run.ok(text)
	if plan == "differs":
		return run.differ(text, "the line there says something else; left")
	if not doc.make_payment_entries:
		return run.differ(text, "Make Draft Payment Entries for Paid Orders is off there; tick it first, line not added")
	companies = {frappe.db.get_value("Account", row.account, "company") for row in doc.payment_accounts}
	if o["--shop"] not in companies:
		return run.differ(text, f"no payment method there has an account of {o['--shop']}; line not added")
	run.change(text)
	if run.apply:
		doc.append("shared_payments", wanted)
		doc.save()


def set_up(frappe, run, o):
	shop, seller = o["--shop"], o["--seller"]
	held_title, owed_title = titles(shop, seller)
	held = ensure_account(frappe, run, seller, held_title, "Asset", "Bank", bank_group(frappe, seller))
	owed = ensure_account(frappe, run, shop, owed_title, "Liability", "", liability_group(frappe, shop))
	if o["--connection"]:
		ensure_line(frappe, run, o, held, owed)


def balance(frappe, account, to):
	"""Debit less credit of the submitted entries up to that day."""
	rows = frappe.get_all(
		"GL Entry",
		filters={"account": account, "is_cancelled": 0, "posting_date": ["<=", to]},
		fields=["debit", "credit"],
	)
	return sum((money(row.debit) - money(row.credit) for row in rows), money(0))


def drafts_waiting(frappe, held, owed):
	entries = frappe.get_all("Payment Entry", filters={"paid_from": held, "docstatus": 0}, pluck="name")
	lines = frappe.get_all(
		"Journal Entry Account", filters={"account": owed, "docstatus": 0, "debit": [">", 0]}, pluck="parent"
	)
	return sorted({*entries, *lines})


def pay_over(frappe, run, o):
	shop, seller, to = o["--shop"], o["--seller"], o["--to"]
	held, owed = (find(frappe, company, title) for company, title in zip((seller, shop), titles(shop, seller)))
	if not held or not owed:
		raise SystemExit("FAILED: the two accounts are not there yet: run this script without --pay-over first")
	held, owed = held.name, owed.name
	amount, why = pay_over_plan(-balance(frappe, owed, to), balance(frappe, held, to), drafts_waiting(frappe, held, owed))
	label = f"Online sales up to {to}, {shop} to {seller}"
	if why:
		return run.differ(label, why)
	if not amount:
		return run.ok(f"{label}: nothing is owed")
	pay_from, receive_in = account_of(frappe, shop, o["--pay-from"]), account_of(frappe, seller, o["--receive-in"])
	for company, account in ((shop, pay_from), (seller, receive_in)):
		if not account:
			raise SystemExit(f"FAILED: no bank or cash account of {company} to use (--pay-from, --receive-in); nothing kept")
	run.change(f"{label}: two drafts of {amount}, from {pay_from} to {receive_in}")
	if not run.apply:
		return None
	paid = frappe.get_doc(
		{
			"doctype": "Journal Entry",
			"voucher_type": "Journal Entry",
			"company": shop,
			"posting_date": to,
			"cheque_no": label[:140],
			"cheque_date": to,
			"user_remark": label,
			"accounts": [
				{"account": owed, "debit_in_account_currency": float(amount)},
				{"account": pay_from, "credit_in_account_currency": float(amount)},
			],
		}
	).insert()
	got = frappe.get_doc(
		{
			"doctype": "Payment Entry",
			"payment_type": "Internal Transfer",
			"company": seller,
			"posting_date": to,
			"paid_from": held,
			"paid_to": receive_in,
			"paid_amount": float(amount),
			"received_amount": float(amount),
			"source_exchange_rate": 1,
			"target_exchange_rate": 1,
			"reference_no": label[:140],
			"reference_date": to,
			"remarks": label,
		}
	).insert()
	say(f"drafts: Journal Entry {paid.name} ({shop}) and Payment Entry {got.name} ({seller}); check and submit both")


def main(argv):
	site, o = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	run = Run(o["apply"])
	try:
		say(f"site {site}, {o['--shop']} is paid for {o['--seller']}: {'APPLY' if run.apply else 'DRY RUN (reading only)'}")
		try:
			for company in (o["--shop"], o["--seller"]):
				if not frappe.db.exists("Company", company):
					raise SystemExit(f"FAILED: no company {company} on this site; nothing done")
			(pay_over if o["pay_over"] else set_up)(frappe, run, o)
		except SystemExit as exc:
			frappe.db.rollback()
			say(str(exc))
			return 1
		except Exception as exc:  # noqa: BLE001 - any failure: roll back and say so
			frappe.db.rollback()
			say(f"FAILED: {type(exc).__name__}: {str(exc)[:300]}")
			say("Nothing from this run was kept.")
			return 1
		verb = "changes made" if run.apply else "changes would be made"
		say(f"{'Applied' if run.apply else 'Dry run'}: {run.changes} {verb}, {run.right} already right, {run.differs} listed.")
		if run.apply:
			frappe.db.commit()
		else:
			frappe.db.rollback()
			say("Nothing was written.")
		return 2 if run.differs else 0
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
