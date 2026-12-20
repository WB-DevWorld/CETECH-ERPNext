"""Consolidated Businesses: the businesses' cost centres, and the monthly split of cash and VAT.

Consolidated Businesses is the shop company: it owns the till and sells everything on the shared
shelves (Frank, 20 Dec 2026). Some of the businesses it sells for are companies of their own that
supply the shop (erpnext/companies/); their goods are the shop's own stock and income, and stay on
the shop's shared cost centre. The others are parts of Consolidated Businesses itself: each is a
cost centre under the group "Businesses" of that company. ERPNext puts the cost centre on every
income and expense line, so profit and loss is already split per business. A sale has one cash line
and one VAT line, though, so the balance sheet is not. This script splits it once a month (Frank, 18
Dec 2026, option A).

Run on the server, inside the site's backend container, as the container's own user (never as
root), from the bench's `sites` folder, as plain Python. It acts as Administrator. Take a backup
first.

	../env/bin/python -W ignore /tmp/business_split.py <site> cost-centres            dry run
	../env/bin/python -W ignore /tmp/business_split.py <site> cost-centres --apply    makes what is missing
	../env/bin/python -W ignore /tmp/business_split.py <site> split 2026-12           dry run: the figures
	../env/bin/python -W ignore /tmp/business_split.py <site> split 2026-12 --apply   a DRAFT Journal Entry

Options: --company <name> (default Consolidated Businesses); for cost-centres, --businesses "A,B"
(default the two named by Frank on 20 Dec 2026).

cost-centres makes, when missing, the group cost centre "Businesses" under the company's top cost
centre, and one cost centre per business under it. It never renames, moves or removes one. A cost
centre of that name elsewhere in the company is listed as differs and left. Staff add later
businesses the same way, by hand, under "Businesses"; the split finds them there.

split works on one calendar month of the company's submitted sales (Sales Invoice and POS Invoice
ledger lines; ERPNext's POS closing posts the till's sales as Sales Invoices). For each sale:

1. Each business's share is its income on that sale divided by the sale's whole income. Income on
   a cost centre outside "Businesses" (an item with no business on it) stays shared.
2. The sale's Cash, Bank and Tax lines (accounts of those Account Types) that sit on a cost centre
   outside "Businesses" are divided by those shares, to the cent; the last cent goes to the largest
   share.

The Journal Entry then moves each account's amounts from the shared cost centre to the businesses'
cost centres: same account, so every account's balance is unchanged and the entry balances. After
it is submitted, ERPNext's Balance Sheet with a business's cost centre as filter shows that
business's cash, bank and VAT. Receivables are not moved: a line on a receivable account needs the
customer and the invoice, so credit sales stay shared and are listed.

The entry is made as a DRAFT, dated the month's last day, titled "Business split YYYY-MM". The
Accounts lead checks and submits it. A month that already has one (draft or submitted) is refused:
cancel it first. The script never submits anything.

Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with differences listed.
"""

import calendar
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

COMPANY = "Consolidated Businesses"
GROUP = "Businesses"
# Frank, 20 Dec 2026: the businesses that stay cost centres of Consolidated Businesses. The other seven
# (KingSales, FLAIROC, Matlao Supplier, Majestic Mane, DesignJenius, Fullfix, Cosmic Electronics) are
# companies of their own that supply the shop (erpnext/companies/).
BUSINESSES = ("Matlao WareHouse Sorter", "Waterhouse Company")
SALES_VOUCHERS = ("Sales Invoice", "POS Invoice")
MOVED_ACCOUNT_TYPES = ("Cash", "Bank", "Tax")
CENT = Decimal("0.01")


def money(value):
	return Decimal(str(value or 0)).quantize(CENT, rounding=ROUND_HALF_UP)


# ---------------------------------------------------------------- the arithmetic (no database)


def shares(income_by_cost_centre, businesses):
	"""Each business's fraction of one sale's income: {cost centre: Decimal}. Empty when the sale
	has no income, or none of it on a business."""
	total = sum((money(v) for v in income_by_cost_centre.values()), Decimal(0))
	if total == 0:
		return {}
	out = {}
	for cc, value in income_by_cost_centre.items():
		if cc in businesses and money(value) != 0:
			out[cc] = money(value) / total
	return out


def divide(amount, fractions):
	"""Divide amount (Decimal, signed) by the fractions, to the cent. The fractions may add up to
	less than 1 (the shared part stays where it is). The rounding difference goes to the largest
	share, so the parts add up to the amount times the fractions' sum, rounded."""
	amount = money(amount)
	if not fractions or amount == 0:
		return {}
	target = (amount * sum(fractions.values())).quantize(CENT, rounding=ROUND_HALF_UP)
	parts = {cc: (amount * f).quantize(CENT, rounding=ROUND_HALF_UP) for cc, f in fractions.items()}
	largest = max(fractions, key=lambda cc: (abs(fractions[cc]), cc))
	parts[largest] += target - sum(parts.values())
	return {cc: v for cc, v in parts.items() if v != 0}


def plan_split(lines, businesses, account_types):
	"""lines: ledger lines of the month's sales, dicts with voucher_type, voucher_no, account,
	cost_center, debit, credit. account_types: {account: (root_type, account_type)}.

	Returns (moves, notes). moves: {(account, from_cc, to_cc): Decimal debit-positive amount moved}.
	notes: lists of what was not moved, for the report."""
	by_voucher = defaultdict(list)
	for line in lines:
		by_voucher[(line["voucher_type"], line["voucher_no"])].append(line)

	moves = defaultdict(Decimal)
	notes = {"no_business_income": [], "receivable_left_shared": Decimal(0), "shared_income": Decimal(0)}
	for voucher, rows in sorted(by_voucher.items()):
		income = defaultdict(Decimal)
		for row in rows:
			root_type, _ = account_types.get(row["account"], (None, None))
			if root_type == "Income":
				income[row["cost_center"]] += money(row["credit"]) - money(row["debit"])
		for cc, value in income.items():
			if cc not in businesses:
				notes["shared_income"] += value
		fractions = shares(income, businesses)
		movable = []
		for row in rows:
			root_type, account_type = account_types.get(row["account"], (None, None))
			if root_type not in ("Asset", "Liability") or row["cost_center"] in businesses:
				continue
			net = money(row["debit"]) - money(row["credit"])
			if account_type == "Receivable":
				notes["receivable_left_shared"] += net
			elif account_type in MOVED_ACCOUNT_TYPES and net != 0:
				movable.append((row["account"], row["cost_center"], net))
		if movable and not fractions:
			notes["no_business_income"].append(voucher[1])
			continue
		for account, from_cc, net in movable:
			for to_cc, part in divide(net, fractions).items():
				moves[(account, from_cc, to_cc)] += part
	return {k: v for k, v in moves.items() if v != 0}, notes


def journal_rows(moves):
	"""The Journal Entry's account rows for the moves: for each move, the business's cost centre gets
	the amount on its usual side and the shared cost centre the opposite, on the same account. Rows
	of one account and cost centre are added together."""
	net = defaultdict(Decimal)
	for (account, from_cc, to_cc), amount in moves.items():
		net[(account, to_cc)] += amount
		net[(account, from_cc)] -= amount
	rows = []
	for (account, cc), amount in sorted(net.items()):
		if amount == 0:
			continue
		rows.append(
			{
				"account": account,
				"cost_center": cc,
				"debit_in_account_currency": float(amount) if amount > 0 else 0,
				"credit_in_account_currency": float(-amount) if amount < 0 else 0,
			}
		)
	return rows


def month_bounds(text):
	try:
		year, month = (int(p) for p in text.split("-"))
		last = calendar.monthrange(year, month)[1]
	except Exception:
		raise SystemExit(f"Month must be written YYYY-MM, for example 2026-12, not {text!r}")
	return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last:02d}"


# ---------------------------------------------------------------- the site


def company_abbr(frappe, company):
	abbr = frappe.db.get_value("Company", company, "abbr")
	if not abbr:
		raise SystemExit(f"REFUSED: there is no company named {company} on this site. Nothing was written.")
	return abbr


def top_cost_centre(frappe, company):
	tops = frappe.get_all(
		"Cost Center",
		filters={"company": company, "is_group": 1, "parent_cost_center": ["is", "not set"]},
		pluck="name",
	)
	if len(tops) != 1:
		raise SystemExit(f"REFUSED: {company} has {len(tops)} top cost centres, expected 1. Nothing was written.")
	return tops[0]


def business_cost_centres(frappe, company, abbr):
	group = f"{GROUP} - {abbr}"
	bounds = frappe.db.get_value("Cost Center", group, ["lft", "rgt", "company", "is_group"], as_dict=True)
	if not bounds or bounds.company != company or not bounds.is_group:
		raise SystemExit(f"REFUSED: no group cost centre {group} in {company}. Run cost-centres first.")
	return set(
		frappe.get_all(
			"Cost Center",
			filters={"company": company, "is_group": 0, "lft": [">", bounds.lft], "rgt": ["<", bounds.rgt]},
			pluck="name",
		)
	)


def run_cost_centres(frappe, company, names, apply):
	abbr = company_abbr(frappe, company)
	top = top_cost_centre(frappe, company)
	differs = 0
	group = f"{GROUP} - {abbr}"
	existing = frappe.db.get_value("Cost Center", group, ["company", "is_group", "parent_cost_center"], as_dict=True)
	if existing and (existing.company != company or not existing.is_group):
		raise SystemExit(f"REFUSED: {group} exists but is not a group cost centre of {company}. Nothing was written.")
	if existing:
		print(f"already there: {group}")
	else:
		print(f"{'made' if apply else 'would be made'}: {group}, a group under {top}")
		if apply:
			frappe.get_doc(
				{"doctype": "Cost Center", "cost_center_name": GROUP, "parent_cost_center": top, "company": company, "is_group": 1}
			).insert()
	for name in names:
		full = f"{name} - {abbr}"
		found = frappe.db.get_value("Cost Center", full, ["parent_cost_center", "is_group"], as_dict=True)
		if found and found.parent_cost_center == group and not found.is_group:
			print(f"already there: {full}")
		elif found:
			differs += 1
			print(f"differs: {full} exists, but not as a cost centre under {group}; left as it is")
		else:
			print(f"{'made' if apply else 'would be made'}: {full}, under {group}")
			if apply:
				frappe.get_doc(
					{"doctype": "Cost Center", "cost_center_name": name, "parent_cost_center": group, "company": company, "is_group": 0}
				).insert()
	if apply:
		frappe.db.commit()
	return 2 if differs else 0


def run_split(frappe, company, month, apply):
	start, end = month_bounds(month)
	abbr = company_abbr(frappe, company)
	businesses = business_cost_centres(frappe, company, abbr)
	title = f"Business split {month}"
	earlier = frappe.get_all(
		"Journal Entry", filters={"company": company, "title": title, "docstatus": ["<", 2]}, pluck="name"
	)
	if earlier:
		raise SystemExit(f"REFUSED: {title} exists already ({', '.join(earlier)}). Cancel it first. Nothing was written.")
	lines = frappe.get_all(
		"GL Entry",
		filters={
			"company": company,
			"is_cancelled": 0,
			"voucher_type": ["in", SALES_VOUCHERS],
			"posting_date": ["between", [start, end]],
		},
		fields=["voucher_type", "voucher_no", "account", "cost_center", "debit", "credit"],
	)
	accounts = {
		a.name: (a.root_type, a.account_type)
		for a in frappe.get_all(
			"Account", filters={"company": company}, fields=["name", "root_type", "account_type"]
		)
	}
	moves, notes = plan_split(lines, businesses, accounts)
	print(f"{company}, {start} to {end}: {len({(l['voucher_type'], l['voucher_no']) for l in lines})} sales, {len(businesses)} businesses")
	totals = defaultdict(Decimal)
	for (account, _from, to_cc), amount in sorted(moves.items()):
		totals[(to_cc, account)] += amount
	for (to_cc, account), amount in sorted(totals.items()):
		print(f"  {to_cc}: {account} {amount:+,.2f}")
	if notes["shared_income"]:
		print(f"note: income {notes['shared_income']:,.2f} sits on cost centres outside {GROUP}; its cash and VAT stay shared")
	if notes["receivable_left_shared"]:
		print(f"note: receivables {notes['receivable_left_shared']:,.2f} from credit sales stay shared")
	for voucher in notes["no_business_income"]:
		print(f"note: {voucher} has no income on a business; nothing of it was moved")
	if not moves:
		print("nothing to move")
		return 0
	if not apply:
		print(f"DRY RUN: a draft Journal Entry '{title}' would be made, dated {end}")
		return 0
	je = frappe.get_doc(
		{
			"doctype": "Journal Entry",
			"voucher_type": "Journal Entry",
			"company": company,
			"posting_date": end,
			"title": title,
			"user_remark": f"{title}: each business's share of the month's sales cash, bank and VAT lines, by its share of each sale's income. Made by business_split.py; check, then submit.",
			"accounts": journal_rows(moves),
		}
	)
	je.insert()
	frappe.db.commit()
	print(f"made: draft Journal Entry {je.name} ({title}), not submitted")
	return 0


def parse(argv):
	if len(argv) < 2 or argv[1] not in ("cost-centres", "split"):
		raise SystemExit(__doc__)
	site, command, rest = argv[0], argv[1], argv[2:]
	apply = "--apply" in rest
	rest = [a for a in rest if a != "--apply"]
	company, names, month = COMPANY, list(BUSINESSES), None
	while rest:
		key = rest.pop(0)
		if key == "--company" and rest:
			company = rest.pop(0)
		elif key == "--businesses" and rest:
			names = [n.strip() for n in rest.pop(0).split(",") if n.strip()]
		elif command == "split" and month is None and not key.startswith("--"):
			month = key
		else:
			raise SystemExit(f"Unknown option {key!r}\n\n{__doc__}")
	if command == "split" and not month:
		raise SystemExit("split needs a month, for example: split 2026-12")
	return site, command, apply, company, names, month


def main(argv):
	site, command, apply, company, names, month = parse(argv)
	import frappe

	frappe.init(site=site, sites_path=".")
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		print(f"Site {site}, Frappe {frappe.__version__}: {command}. {'APPLY' if apply else 'DRY RUN: reads only'}.")
		if command == "cost-centres":
			return run_cost_centres(frappe, company, names, apply)
		return run_split(frappe, company, month, apply)
	except SystemExit as exc:
		frappe.db.rollback()
		print(exc)
		return 1
	except BaseException as exc:
		frappe.db.rollback()
		print(f"FAILED, nothing written: {exc!r}")
		return 1
	finally:
		try:
			frappe.destroy()
		except Exception:
			pass


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
