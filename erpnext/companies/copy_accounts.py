"""Give one company the accounts another has (Frank, 21 Dec 2026: "create all the financial accounts
needed" for the shop's till).

CETECH Ghana's chart has accounts staff added over time (MTN Mobile Money, Card Settlement Clearing,
Paystack Clearing, Till Cash, Petty Cash, Gateway Charges, withholding tax and so on). A company made
later (Consolidated Businesses, the seven businesses) starts with ERPNext's standard chart. This script
makes, in the target company, every enabled account of the source company that the target lacks:
same account name, same account type, under the target's group of the same name.

Run from the bench's `sites` folder, as plain Python (never with bench console):

        ../env/bin/python /path/to/copy_accounts.py <site> --to "Consolidated Businesses"            # dry run
        ../env/bin/python /path/to/copy_accounts.py <site> --to "Consolidated Businesses" --apply
        options: --from "CETECH Ghana" (default)

Without --apply it only reads. With --apply it writes in one go: if a step fails, nothing is kept. A
second run changes nothing. It never renames, changes or removes an account.

Left out, and listed: an account tied to a Bank Account record (a real bank account of the source
company; the target needs its own, with its own bank details), and an account whose group the target
does not have. Groups are not copied, only accounts that take entries. Account numbers are not copied.

Then `shop_till.py` puts the matching accounts on the till's payment methods.

Nothing here prints a password, a key, an account number or a customer's details.
"""

import sys

SOURCE = "CETECH Ghana"


def say(text):
    print(text, flush=True)


def plan(source_accounts, target_names, target_groups, bank_linked):
    """What to make.

    source_accounts: [dict(account_name, parent_name, account_type, account_currency, tax_rate)];
    target_names: set of the target's account names (leaf and group); target_groups: {group's
    account_name: group's full name in the target}; bank_linked: set of source account_names tied
    to a Bank Account. Returns (make, skipped): make [dict(...source fields, parent_account)];
    skipped [(account_name, why)].
    """
    make, skipped = [], []
    for a in sorted(source_accounts, key=lambda a: (a["parent_name"], a["account_name"])):
        name = a["account_name"]
        if name in target_names:
            continue
        if name in bank_linked:
            skipped.append((name, "a real bank account of the source company; give the target its own"))
            continue
        parent = target_groups.get(a["parent_name"])
        if not parent:
            skipped.append((name, f"the target has no group {a['parent_name']}"))
            continue
        make.append({**a, "parent_account": parent})
    return make, skipped


def read(source, target):
    import frappe

    groups = {
        g.name: g.account_name
        for g in frappe.get_all("Account", filters={"company": source, "is_group": 1}, fields=["name", "account_name"])
    }
    source_accounts = [
        {
            "account_name": a.account_name,
            "parent_name": groups.get(a.parent_account, ""),
            "account_type": a.account_type or "",
            "account_currency": a.account_currency,
            "tax_rate": a.tax_rate or 0,
            "name": a.name,
        }
        for a in frappe.get_all(
            "Account",
            filters={"company": source, "is_group": 0, "disabled": 0},
            fields=["name", "account_name", "parent_account", "account_type", "account_currency", "tax_rate"],
        )
    ]
    target = frappe.get_all("Account", filters={"company": target}, fields=["name", "account_name", "is_group"])
    target_names = {a.account_name for a in target}
    target_groups = {a.account_name: a.name for a in target if a.is_group}
    linked = set(frappe.get_all("Bank Account", filters={"company": source}, pluck="account"))
    bank_linked = {a["account_name"] for a in source_accounts if a["name"] in linked}
    return source_accounts, target_names, target_groups, bank_linked


def parse(argv):
    opts = {"--from": SOURCE, "--to": None}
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
    if len(rest) != 1 or not opts["--to"]:
        raise SystemExit(__doc__)
    if opts["--to"] == opts["--from"]:
        raise SystemExit("--to and --from name the same company")
    return rest[0], opts["--from"], opts["--to"], apply


def main():
    site, source, target, apply = parse(sys.argv[1:])
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    frappe.set_user("Administrator")
    try:
        for c in (source, target):
            if not frappe.db.exists("Company", c):
                raise SystemExit(f"FAILED: no company {c} on {site}; nothing done")
        say(f"site {site}, accounts of {source} -> {target}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
        make, skipped = plan(*read(source, target))
        for name, why in skipped:
            say(f"{name}: left out ({why})")
        try:
            for a in make:
                say(f"{a['account_name']} under {a['parent_account']} ({a['account_type'] or 'no type'}): "
                    f"missing -> {'made' if apply else 'would be made'}")
                if apply:
                    frappe.get_doc({
                        "doctype": "Account",
                        "company": target,
                        "account_name": a["account_name"],
                        "parent_account": a["parent_account"],
                        "account_type": a["account_type"],
                        "account_currency": a["account_currency"],
                        "tax_rate": a["tax_rate"],
                        "is_group": 0,
                    }).insert()
        except Exception as e:  # noqa: BLE001 - any failure: roll back and say so
            frappe.db.rollback()
            say(f"FAILED: {type(e).__name__}: {str(e)[:300]}")
            say("Nothing from this run was kept.")
            raise SystemExit(1) from None
        say(f"{'Applied' if apply else 'Dry run'}: {len(make)} {'made' if apply else 'to make'}, {len(skipped)} left out.")
        if apply:
            frappe.db.commit()
            say("Written." if make else "Nothing needed writing.")
        else:
            frappe.db.rollback()
            say("Nothing was written.")
    finally:
        frappe.destroy()


if __name__ == "__main__":
    main()
