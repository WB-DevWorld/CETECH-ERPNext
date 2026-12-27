"""The shop's till: a POS Profile for Consolidated Businesses (Frank, 21 Dec 2026, ADR-0011).

The shop company sells everything at the till, so it needs a till of its own. CETECH Ghana keeps its
till ("Nmai Dzorn Branch"). This script makes the shop's till, when missing, from the shop company's
own records, and takes the payment methods from an existing till.

Run from the bench's `sites` folder, as plain Python (never with bench console):

        ../env/bin/python /path/to/shop_till.py <site>                      # dry run
        ../env/bin/python /path/to/shop_till.py <site> --apply
        options: --company "Consolidated Businesses"  --name "Consolidated Businesses Till"
                 --copy-from "Nmai Dzorn Branch"  --warehouse "Stores - CB"

Without --apply it only reads. With --apply it writes in one go: if a step fails, nothing is kept.
A second run changes nothing; a till that exists is only checked, never changed.

The till gets: the company, its warehouse, its main cost centre and write-off account (Write Off -
<abbr>), the price list "Standard Selling (incl. VAT)", the company's "Inclusive - Ghana Standard Sales
2026" template (tax inside the shelf price; left empty when that template is disabled, i.e. VAT off),
the payment methods of the --copy-from till with the same default, the print format "Shop receipt" when
it exists (erpnext/receipts), Sales Channel "Shop till" when that field exists
(erpnext/bridge/sales_channels.py), and the account its Cash goes to as Account for Change Amount
(till_change.py says why). A payment method needs an account for the company (Mode of
Payment Account): one missing gets the company's account of the same name as the copied till's
company uses (MTN Mobile Money - CETECH -> MTN Mobile Money - CB; make them first with
copy_accounts.py), else, for Cash, the company's default cash account; any other missing one stops
the run and is named.

Cashiers are not added: staff add them under "Applicable for Users" on the till.

Nothing here prints a password, a key, an account number or a customer's details.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import till_change  # noqa: E402 - the folder comes first

COMPANY = "Consolidated Businesses"
COPY_FROM = "Nmai Dzorn Branch"
PRICE_LIST = "Standard Selling (incl. VAT)"
INCLUSIVE = "Inclusive - Ghana Standard Sales 2026"
PRINT_FORMAT = "Shop receipt"
CHANNEL = "Shop till"


def say(text):
    print(text, flush=True)


def default_till_name(company):
    return f"{company} Till"


def payment_rows(source_rows, accounts, candidates):
    """The till's payment rows, and what is missing.

    source_rows: [(mode, default)] from the till copied from; accounts: {mode: account for the
    company or ""}; candidates: {mode: the company's account to use when it has none, or ""} (the
    company's account of the same name as the copied till's company uses, else for a Cash method its
    default cash account). Returns (rows, accounts_to_add, missing): rows as dicts; accounts_to_add
    [(mode, account)]; missing [mode] that have no account and no candidate.
    """
    rows, add, missing = [], [], []
    have_default = any(d for _, d in source_rows)
    for i, (mode, default) in enumerate(source_rows):
        if not accounts.get(mode):
            if candidates.get(mode):
                add.append((mode, candidates[mode]))
            else:
                missing.append(mode)
        rows.append({"mode_of_payment": mode, "default": 1 if (default or (not have_default and i == 0)) else 0})
    return rows, add, missing


def candidate_for(source_account, abbr, exists, mode_type, cash_account):
    """The target company's account for a payment method: same account name, else cash for Cash."""
    if source_account and " - " in source_account:
        name = f"{source_account.rsplit(' - ', 1)[0]} - {abbr}"
        if exists(name):
            return name
    if mode_type == "Cash" and cash_account:
        return cash_account
    return ""


class Run:
    def __init__(self, apply):
        self.apply = apply
        self.changes = 0
        self.right = 0
        self.notes = 0

    def change(self, text):
        self.changes += 1
        say(f"{text}: {'changed' if self.apply else 'would change'}")

    def ok(self, text):
        self.right += 1
        say(f"{text}: already right")

    def note(self, text, why):
        self.notes += 1
        say(f"{text}: note ({why})")


def check_existing(run, name, company, inclusive):
    import frappe

    p = frappe.get_doc("POS Profile", name)
    if p.company != company:
        raise SystemExit(f"FAILED: till {name} exists but belongs to {p.company}; nothing done")
    run.ok(f"till {name} (company {company})")
    if (p.taxes_and_charges or "") == inclusive:
        run.ok(f"till {name}, Taxes and Charges")
    else:
        run.note(
            f"till {name}, Taxes and Charges: {p.taxes_and_charges or '(empty)'}",
            "left as it is; use ../tax/company_tax.py to set it",
        )
    if p.selling_price_list != PRICE_LIST:
        run.note(f"till {name}, price list {p.selling_price_list}", "left as it is")
    if p.account_for_change_amount:
        run.ok(f"till {name}, Account for Change Amount")
    else:
        run.note(f"till {name}, Account for Change Amount: (empty)", "fill it with till_change.py")


def make(run, name, company, abbr, copy_from, warehouse):
    import frappe

    comp = frappe.get_cached_value(
        "Company",
        company,
        ["cost_center", "write_off_account", "default_cash_account", "default_currency"],
        as_dict=True,
    )
    write_off = comp.write_off_account or frappe.db.get_value(
        "Account", {"company": company, "account_name": "Write Off", "is_group": 0}, "name"
    )
    problems = []
    if not frappe.db.exists("Warehouse", {"name": warehouse, "company": company, "is_group": 0}):
        problems.append(f"no warehouse {warehouse} of {company}")
    if not comp.cost_center:
        problems.append(f"{company} has no main cost centre")
    if not write_off:
        problems.append(f"{company} has no Write Off account")
    if not frappe.db.exists("Price List", PRICE_LIST):
        problems.append(f"no price list {PRICE_LIST}")
    if not frappe.db.exists("POS Profile", copy_from):
        problems.append(f"no till {copy_from} to take the payment methods from")
    if problems:
        raise SystemExit("FAILED: " + "; ".join(problems) + ". Nothing done.")

    src = frappe.get_doc("POS Profile", copy_from)
    source_rows = [(r.mode_of_payment, int(r.default or 0)) for r in src.payments]
    modes = [m for m, _ in source_rows]
    accounts = {
        m: frappe.db.get_value(
            "Mode of Payment Account", {"parent": m, "company": company}, "default_account"
        )
        or ""
        for m in modes
    }
    candidates = {}
    for m in modes:
        source_account = frappe.db.get_value(
            "Mode of Payment Account", {"parent": m, "company": src.company}, "default_account"
        )
        candidates[m] = candidate_for(
            source_account,
            abbr,
            lambda n: frappe.db.exists("Account", {"name": n, "company": company, "is_group": 0}),
            frappe.db.get_value("Mode of Payment", m, "type"),
            comp.default_cash_account,
        )
    rows, add, missing = payment_rows(source_rows, accounts, candidates)
    if missing:
        raise SystemExit(
            "FAILED: these payment methods have no account for "
            f"{company}: {', '.join(missing)}. Run copy_accounts.py first, or add one on each Mode of "
            "Payment (Accounts table), then run again. Nothing done."
        )
    for mode, account in add:
        run.change(f"payment method {mode}: account for {company} empty -> {account}")
        if run.apply:
            mop = frappe.get_doc("Mode of Payment", mode)
            mop.append("accounts", {"company": company, "default_account": account})
            mop.save()

    inc = f"{INCLUSIVE} - {abbr}"
    inc_on = frappe.db.get_value("Sales Taxes and Charges Template", inc, "disabled") == 0
    doc = {
        "doctype": "POS Profile",
        "name": name,
        "__newname": name,
        "company": company,
        "currency": comp.default_currency,
        "warehouse": warehouse,
        "cost_center": comp.cost_center,
        "write_off_account": write_off,
        "write_off_cost_center": comp.cost_center,
        "selling_price_list": PRICE_LIST,
        "taxes_and_charges": inc if inc_on else "",
        "payments": rows,
        # Without it, ERPNext's screen takes the cash of the login's default company (till_change.py).
        "account_for_change_amount": till_change.cash_account(
            [
                (r["mode_of_payment"], frappe.db.get_value("Mode of Payment", r["mode_of_payment"], "type"), r["default"])
                for r in rows
            ],
            {**accounts, **dict(add)},
            comp.default_cash_account,
        ),
    }
    if frappe.db.exists("Print Format", PRINT_FORMAT):
        doc["print_format"] = PRINT_FORMAT
    meta = frappe.get_meta("POS Profile")
    channel_field = next(
        (f.fieldname for f in meta.fields if f.fieldtype == "Link" and f.options == "Sales Channel"),
        None,
    )
    if channel_field and frappe.db.exists("Sales Channel", CHANNEL):
        doc[channel_field] = CHANNEL
    summary = (
        f"warehouse {warehouse}, cost centre {comp.cost_center}, price list {PRICE_LIST}, "
        f"tax {doc['taxes_and_charges'] or '(none: VAT off)'}, change from {doc['account_for_change_amount'] or '(none)'}, payments "
        + ", ".join(f"{r['mode_of_payment']}{' (default)' if r['default'] else ''}" for r in rows)
        + (f", print format {PRINT_FORMAT}" if "print_format" in doc else "")
        + (f", channel {CHANNEL}" if channel_field and channel_field in doc else "")
    )
    run.change(f"till {name}: missing -> made ({summary})")
    if run.apply:
        frappe.get_doc(doc).insert()


def parse(argv):
    opts = {"--company": COMPANY, "--copy-from": COPY_FROM, "--name": None, "--warehouse": None}
    rest, apply = [], False
    it = iter(argv)
    for a in it:
        if a == "--apply":
            apply = True
        elif a in opts:
            opts[a] = next(it, "")
        elif a.startswith("--"):
            raise SystemExit(f"unknown option {a}\n{__doc__}")
        else:
            rest.append(a)
    if len(rest) != 1:
        raise SystemExit(__doc__)
    return rest[0], opts, apply


def main():
    site, opts, apply = parse(sys.argv[1:])
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    frappe.set_user("Administrator")
    run = Run(apply)
    company = opts["--company"]
    try:
        if not frappe.db.exists("Company", company):
            raise SystemExit(f"FAILED: no company {company} on {site}; nothing done")
        abbr = frappe.get_cached_value("Company", company, "abbr")
        name = opts["--name"] or default_till_name(company)
        warehouse = opts["--warehouse"] or f"Stores - {abbr}"
        say(f"site {site}, company {company} ({abbr}), till {name}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
        try:
            if frappe.db.exists("POS Profile", name):
                check_existing(run, name, company, f"{INCLUSIVE} - {abbr}")
            else:
                make(run, name, company, abbr, opts["--copy-from"], warehouse)
        except SystemExit:
            frappe.db.rollback()
            raise
        except Exception as e:  # noqa: BLE001 - any failure: roll back and say so
            frappe.db.rollback()
            say(f"FAILED: {type(e).__name__}: {str(e)[:300]}")
            say("Nothing from this run was kept.")
            raise SystemExit(1) from None
        done = f"{run.changes} {'changes made' if apply else 'changes would be made'}"
        say(f"{'Applied' if apply else 'Dry run'}: {done}, {run.right} already right, {run.notes} notes.")
        if apply:
            frappe.db.commit()
            say("Written." if run.changes else "Nothing needed writing.")
        else:
            frappe.db.rollback()
            say("Nothing was written.")
    finally:
        frappe.destroy()


if __name__ == "__main__":
    main()
