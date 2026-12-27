"""Fill in the Account for Change Amount of each till, and count the till sales whose change was booked wrongly.

Found by selling on the till's real screen, 27 Dec 2026. ERPNext's screen takes the cash account of the
login's default company first and the till's company afterwards. At a till of another company whose POS
Profile names no Account for Change Amount, a sale then carries the wrong company's account. ERPNext
takes the change only out of a payment on that very account, so it stays in the cash account: 25 paid
with a note of 30 stands in the books as 30 in cash, and 5 stay on the customer's account. What the
drawer holds, and the count at closing, are right.

    python till_change.py <site>            only reads and says what it would do
    python till_change.py <site> --apply    fills the empty field of each till in use

It fills the field only where it is empty, with the account the till's Cash payment method uses for the
till's company, else the company's own cash account. A till that names another account is only pointed
out: a person chose it. Sales are never changed. The count at the end tells accounts whether there is
anything to correct; add --sales to see the names of those sales and the amount left in cash for each.

Those names and amounts are the company's own: read them on the site, never copy them into a repository.

Run inside the bench (sites folder) with the env's Python. The last line repeats the outcome.
"""

import sys


def say(text):
    print(text, flush=True)


def cash_account(payments, accounts, default_cash):
    """The account a till's cash goes to.

    ``payments``: ``[(way of paying, its type, 1 when the till starts with it)]`` in the till's order.
    ``accounts``: ``{way of paying: account for the till's company}``. The till's own Cash comes first,
    the one it starts with before any other; without one, the company's cash account.
    """
    cash = [(way, first) for way, kind, first in payments if kind == "Cash" and accounts.get(way)]
    cash.sort(key=lambda row: not row[1])
    return accounts[cash[0][0]] if cash else (default_cash or "")


def judge(present, present_company, company, cash_accounts, wanted):
    """``(what, why)`` for one till: "right", "fill", "note" or "stuck".

    ``cash_accounts``: every account the till's ways of paying go to.
    """
    if not present:
        if wanted:
            return "fill", wanted
        return "stuck", f"no Cash payment method with an account for {company}, and no cash account on it"
    if present_company != company:
        return "note", f"{present} belongs to {present_company}; it should be {wanted or 'one of ' + company}"
    if present not in cash_accounts:
        return "note", (
            f"no payment method of this till goes to {present}, so change is never taken out of cash; "
            f"{wanted} would be right"
        )
    return "right", present


def left_in_cash(sale, paid_to):
    """Whether a sale's change stayed in the cash account: nothing was paid on the account it names."""
    return bool(sale["change"]) and sale["account"] not in paid_to


def tills(apply):
    import frappe

    totals = {"right": 0, "fill": 0, "note": 0, "stuck": 0}
    for name in frappe.get_all("POS Profile", {"disabled": 0}, pluck="name", order_by="name"):
        profile = frappe.get_doc("POS Profile", name)
        payments = [
            (row.mode_of_payment, frappe.db.get_value("Mode of Payment", row.mode_of_payment, "type"), row.default)
            for row in profile.payments
        ]
        accounts = {
            way: frappe.db.get_value(
                "Mode of Payment Account", {"parent": way, "company": profile.company}, "default_account"
            )
            for way, _kind, _first in payments
        }
        wanted = cash_account(
            payments, accounts, frappe.db.get_value("Company", profile.company, "default_cash_account")
        )
        present = profile.account_for_change_amount
        what, why = judge(
            present,
            frappe.db.get_value("Account", present, "company") if present else None,
            profile.company,
            set(accounts.values()),
            wanted,
        )
        totals[what] += 1
        if what == "fill":
            say(f"till {name} ({profile.company}): Account for Change Amount empty -> {why}: {'filled in' if apply else 'would fill in'}")
            if apply:
                profile.account_for_change_amount = why
                profile.save()
        elif what == "right":
            say(f"till {name} ({profile.company}): already right ({why})")
        else:
            say(f"till {name} ({profile.company}): LEFT AS IT IS, {why}")
    return totals


def sales(names):
    """Counts the submitted till sales whose change stayed in cash, for each till; reading only."""
    import frappe

    if frappe.utils.cint(frappe.db.get_single_value("POS Settings", "post_change_gl_entries")):
        say("sales: this site books its own lines for change, so none is looked at here. Ask accounts.")
        return None
    wrong = {}
    for kind in ("Sales Invoice", "POS Invoice"):
        filters = {"docstatus": 1, "change_amount": [">", 0]}
        if kind == "Sales Invoice":
            filters |= {"is_pos": 1}
            if frappe.get_meta(kind).has_field("is_consolidated"):
                filters |= {"is_consolidated": 0}
        rows = frappe.get_all(
            kind,
            filters,
            ["name", "pos_profile", "company", "posting_date", "change_amount as change", "account_for_change_amount as account"],
            order_by="posting_date, name",
        )
        paid_to = {}
        for start in range(0, len(rows), 500):
            for row in frappe.get_all(
                "Sales Invoice Payment",
                {"parenttype": kind, "parent": ["in", [r.name for r in rows[start : start + 500]]], "amount": ["!=", 0]},
                ["parent", "account"],
            ):
                paid_to.setdefault(row.parent, set()).add(row.account)
        found = [row for row in rows if left_in_cash(row, paid_to.get(row.name, set()))]
        say(f"{kind}: {len(rows)} till sales with change, {len(found)} where the change stayed in the cash account")
        for row in found:
            key = (row.pos_profile or "(no till)", row.company)
            wrong.setdefault(key, []).append((kind, row))
    for (till, company), found in sorted(wrong.items()):
        days = [str(row.posting_date) for _kind, row in found]
        say(f"till {till} ({company}): {len(found)} sales to correct, from {min(days)} to {max(days)}")
        if names:
            for kind, row in found:
                say(f"  {kind} {row.name}: {row.change} left in cash")
    return sum(len(found) for found in wrong.values())


def parse(argv):
    site = [a for a in argv if not a.startswith("--")]
    unknown = [a for a in argv if a.startswith("--") and a not in ("--apply", "--sales")]
    if len(site) != 1 or unknown:
        raise SystemExit(__doc__)
    return site[0], "--apply" in argv, "--sales" in argv


def main():
    site, apply, names = parse(sys.argv[1:])
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    frappe.set_user("Administrator")
    try:
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
        try:
            totals = tills(apply)
        except Exception as e:  # noqa: BLE001 - any failure: roll back and say so
            frappe.db.rollback()
            say(f"FAILED: {type(e).__name__}: {str(e)[:300]}. Nothing from this run was kept.")
            raise SystemExit(1) from None
        if apply:
            frappe.db.commit()
        wrong = sales(names)
        say(
            f"{'Applied' if apply else 'Dry run'}: {totals['fill']} tills {'filled in' if apply else 'would be filled in'}, "
            f"{totals['right']} already right, {totals['note'] + totals['stuck']} for a person to look at; "
            + ("sales not looked at." if wrong is None else f"{wrong} sales whose change stayed in cash, none changed.")
        )
    finally:
        frappe.db.rollback()
        frappe.destroy()


if __name__ == "__main__":
    main()
