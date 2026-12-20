"""Ghana sales tax for one ERPNext company, and its VAT switch (Frank, 18 Dec 2026).

Any company can charge VAT, NHIL and GETFund, and can switch them off and on again. When staff add a
company, ERPNext makes its own "Ghana Tax" templates with VAT 15% only, which is wrong for Ghana. This
script gives a named company the right set-up and does the switch.

Run from the bench's `sites` folder, as plain Python (never with bench console):

        ../env/bin/python /path/to/company_tax.py <site> --company "<name>"              # set-up
        ../env/bin/python /path/to/company_tax.py <site> --company "<name>" --vat off    # switch off
        ../env/bin/python /path/to/company_tax.py <site> --company "<name>" --vat on     # switch on

Without --apply it only reads, and says what it would change. With --apply it writes, in one go: if a
step fails, nothing is kept. A second run changes nothing.

Set-up (no --vat):
  1. the accounts Output VAT Payable, Output NHIL Payable and Output GETFund Payable (type Tax), under
     the company's Duties and Taxes group;
  2. two sales templates, each with VAT 15%, NHIL 2.5% and GETFund 2.5% on the net total (the rule
     from 1 Jan 2026): "Exclusive - Ghana Standard Sales 2026" (tax added on top, the company's
     default) and "Inclusive - Ghana Standard Sales 2026" (tax inside the price, for tills);
  3. ERPNext's own "Ghana Tax" sales template for the company is disabled and stops being the default;
     its "Ghana Tax" item tax template gets the three rows; a "Ghana Tax" purchase template is only
     reported (the purchase set-up is step 6);
  4. a Tax Rule: Sales, customer group Wholesale (and so its sub-groups), the Exclusive template,
     priority 0, so invoices and orders a script makes for trade customers get tax;
  5. each till (POS Profile) of the company with no template gets the Inclusive one;
  6. purchases (Frank, 20 Dec 2026: the shop buys from the businesses, ADR-0011): the accounts Input VAT
     Recoverable, Input NHIL Recoverable and Input GETFund Recoverable (type Tax, same group), and the
     purchase template "Ghana Standard Purchase 2026" with the three on the net total, the company's
     default. The levies are input-deductible under the VAT Act 2025;
  7. two Tax Rules for trade between the companies (made when the "Internal" groups exist, see
     erpnext/companies/business_companies.py): Sales to customer group Internal -> the Exclusive
     template, and Purchase from supplier group Internal -> the purchase template. So a business's
     invoice to the shop carries VAT, and ERPNext's "Make Inter Company Purchase Invoice" gives the
     shop the matching input VAT.
  A company whose VAT is switched off is set up with the templates switched off.

--vat off: each till of the company that names the Inclusive template is emptied; then the Exclusive
template stops being the default and is disabled, and the Inclusive one and the purchase template are
disabled (a company that is not VAT-registered cannot reclaim input VAT). ERPNext ignores
a Tax Rule whose template is disabled, so the rule stays. New invoices then carry no tax; invoices
already made do not change.

--vat on: the reverse: the three templates enabled, Exclusive the default again, each till of the company
with no template gets the Inclusive one.

Nothing here prints a password, a key, an account number or a customer's details.
"""

import sys

EXCLUSIVE = "Exclusive - Ghana Standard Sales 2026"
INCLUSIVE = "Inclusive - Ghana Standard Sales 2026"
ERPNEXT_OWN = "Ghana Tax"
OUTPUT_TAXES = (
    ("Output VAT Payable", 15.0),
    ("Output NHIL Payable", 2.5),
    ("Output GETFund Payable", 2.5),
)
INPUT_TAXES = (
    ("Input VAT Recoverable", 15.0),
    ("Input NHIL Recoverable", 2.5),
    ("Input GETFund Recoverable", 2.5),
)
PURCHASE = "Ghana Standard Purchase 2026"
PURCHASE_TEMPLATE = "Purchase Taxes and Charges Template"
INTERNAL = "Internal"
TAX_GROUP = "Duties and Taxes"
WHOLESALE = "Wholesale"
SALES_TEMPLATE = "Sales Taxes and Charges Template"


def say(text):
    print(text, flush=True)


def tax_rows(accounts, included):
    """The rows of a sales template: one per output tax, each on the net total."""
    return [
        {
            "charge_type": "On Net Total",
            "account_head": account,
            "rate": rate,
            "description": account.rsplit(" - ", 1)[0],
            "included_in_print_rate": 1 if included else 0,
        }
        for account, rate in accounts
    ]


def rows_differ(have, want):
    """True when a template's rows are not the wanted ones (account, rate, included, charge type)."""

    def key(r):
        return (
            r["account_head"],
            float(r["rate"]),
            int(r.get("included_in_print_rate") or 0),
            r["charge_type"],
        )

    return sorted(key(r) for r in have) != sorted(key(r) for r in want)


def switch_plan(vat, templates, tills):
    """What the switch has to change, as (doctype, name, field, value) in the order it must be written.

    templates: {template name: {"disabled": 0/1, "is_default": 0/1}} for the company's Exclusive and
    Inclusive templates (keys `exclusive`, `inclusive`). tills: {till name: its template or ""}.
    Turning off empties the tills before disabling the template they name, and turning on enables the
    templates before a till names one again, so no save meets a disabled template.
    """
    exc, inc = templates["exclusive"], templates["inclusive"]
    out = []
    if vat == "off":
        for till, template in sorted(tills.items()):
            if template == inc["name"]:
                out.append(("POS Profile", till, "taxes_and_charges", ""))
        if exc["is_default"]:
            out.append((SALES_TEMPLATE, exc["name"], "is_default", 0))
        if not exc["disabled"]:
            out.append((SALES_TEMPLATE, exc["name"], "disabled", 1))
        if not inc["disabled"]:
            out.append((SALES_TEMPLATE, inc["name"], "disabled", 1))
    else:
        if exc["disabled"]:
            out.append((SALES_TEMPLATE, exc["name"], "disabled", 0))
        if not exc["is_default"]:
            out.append((SALES_TEMPLATE, exc["name"], "is_default", 1))
        if inc["disabled"]:
            out.append((SALES_TEMPLATE, inc["name"], "disabled", 0))
        for till, template in sorted(tills.items()):
            if not template:
                out.append(("POS Profile", till, "taxes_and_charges", inc["name"]))
    return out


class Run:
    def __init__(self, company, apply):
        self.company = company
        self.apply = apply
        self.changes = 0
        self.right = 0
        self.notes = 0
        self.abbr = None

    def full(self, name):
        return f"{name} - {self.abbr}"

    def change(self, text):
        self.changes += 1
        say(f"{text}: {'changed' if self.apply else 'would change'}")

    def ok(self, text):
        self.right += 1
        say(f"{text}: already right")

    def note(self, text, why):
        self.notes += 1
        say(f"{text}: note ({why})")


# ---------------------------------------------------------------- set-up steps


def ensure_accounts(run, taxes=OUTPUT_TAXES):
    import frappe

    parent = frappe.db.get_value(
        "Account",
        {"company": run.company, "is_group": 1, "account_name": TAX_GROUP},
        "name",
    )
    accounts = []
    for name, rate in taxes:
        found = frappe.db.get_value(
            "Account",
            {"company": run.company, "account_name": name, "is_group": 0},
            "name",
        )
        if found:
            run.ok(f"account {found}")
            accounts.append((found, rate))
            continue
        if not parent:
            raise SystemExit(
                f"FAILED: no {TAX_GROUP} group in {run.company}'s chart; nothing done"
            )
        run.change(
            f"account {run.full(name)}: missing -> made under {parent}, type Tax"
        )
        if run.apply:
            doc = frappe.get_doc(
                {
                    "doctype": "Account",
                    "account_name": name,
                    "parent_account": parent,
                    "company": run.company,
                    "is_group": 0,
                    "account_type": "Tax",
                    "tax_rate": rate,
                }
            ).insert()
            accounts.append((doc.name, rate))
        else:
            accounts.append((run.full(name), rate))
    return accounts


def ensure_template(run, title, accounts, included, default, vat_on):
    import frappe

    name = run.full(title)
    want_rows = tax_rows(accounts, included)
    want_disabled = 0 if vat_on else 1
    want_default = 1 if (default and vat_on) else 0
    if not frappe.db.exists(SALES_TEMPLATE, name):
        run.change(
            f"sales tax template {name}: missing -> made, "
            + ("tax inside the price" if included else "tax added on top")
            + (", default" if want_default else "")
            + (", disabled (VAT is off)" if want_disabled else "")
        )
        if run.apply:
            frappe.get_doc(
                {
                    "doctype": SALES_TEMPLATE,
                    "title": title,
                    "company": run.company,
                    "is_default": want_default,
                    "disabled": want_disabled,
                    "taxes": want_rows,
                }
            ).insert()
        return name
    doc = frappe.get_doc(SALES_TEMPLATE, name)
    changed = False
    if rows_differ([r.as_dict() for r in doc.taxes], want_rows):
        run.change(
            f"sales tax template {name}: rows -> VAT 15%, NHIL 2.5%, GETFund 2.5% on the net total"
        )
        doc.set("taxes", want_rows)
        changed = True
    else:
        run.ok(f"sales tax template {name}, rows")
    if default and vat_on and not doc.is_default:
        run.change(f"sales tax template {name}, default: no -> yes")
        doc.is_default = 1
        changed = True
    if changed and run.apply:
        doc.save()
    return name


def vat_is_on(run):
    """A company's VAT counts as off when its Exclusive template exists and is disabled."""
    import frappe

    name = run.full(EXCLUSIVE)
    if not frappe.db.exists(SALES_TEMPLATE, name):
        return True
    return not frappe.db.get_value(SALES_TEMPLATE, name, "disabled")


def tidy_erpnext_own(run, accounts):
    import frappe

    name = frappe.db.get_value(
        SALES_TEMPLATE, {"title": ERPNEXT_OWN, "company": run.company}, "name"
    )
    if name:
        doc = frappe.get_doc(SALES_TEMPLATE, name)
        if doc.disabled and not doc.is_default:
            run.ok(f"ERPNext's own sales template {name}, disabled")
        else:
            run.change(
                f"ERPNext's own sales template {name} (VAT only): -> not the default, disabled"
            )
            if run.apply:
                doc.is_default = 0
                doc.disabled = 1
                doc.save()
    item = frappe.db.get_value(
        "Item Tax Template", {"title": ERPNEXT_OWN, "company": run.company}, "name"
    )
    if item:
        doc = frappe.get_doc("Item Tax Template", item)
        have = {r.tax_type: float(r.tax_rate) for r in doc.taxes}
        want = {a: r for a, r in accounts}
        if have == want:
            run.ok(f"item tax template {item}, rows")
        else:
            run.change(
                f"item tax template {item}: rows -> VAT 15%, NHIL 2.5%, GETFund 2.5%"
            )
            if run.apply:
                doc.set("taxes", [{"tax_type": a, "tax_rate": r} for a, r in accounts])
                doc.save()
    purchase = frappe.db.get_value(
        "Purchase Taxes and Charges Template",
        {"title": ERPNEXT_OWN, "company": run.company},
        "name",
    )
    if purchase:
        run.note(
            f"purchase tax template {purchase}",
            "ERPNext's own, VAT only; not used (step 6 makes the right one)",
        )


def ensure_rule(run, exclusive):
    import frappe

    if not frappe.db.exists("Customer Group", WHOLESALE):
        run.note(
            f"tax rule for customer group {WHOLESALE}",
            "no such customer group on this site; no rule made",
        )
        return
    found = frappe.db.get_value(
        "Tax Rule",
        {
            "tax_type": "Sales",
            "company": run.company,
            "customer_group": WHOLESALE,
            "sales_tax_template": exclusive,
        },
        "name",
    )
    if found:
        run.ok(f"tax rule {found} (Sales, {WHOLESALE}, {exclusive})")
        return
    run.change(
        f"tax rule: Sales, customer group {WHOLESALE}, {exclusive}, priority 0: missing -> made"
    )
    if run.apply:
        frappe.get_doc(
            {
                "doctype": "Tax Rule",
                "tax_type": "Sales",
                "company": run.company,
                "customer_group": WHOLESALE,
                "sales_tax_template": exclusive,
                "priority": 0,
            }
        ).insert()


def purchase_rows(accounts):
    """The rows of the purchase template: one per input tax, each on the net total, added."""
    return [
        {
            "charge_type": "On Net Total",
            "account_head": account,
            "rate": rate,
            "description": account.rsplit(" - ", 1)[0],
            "category": "Total",
            "add_deduct_tax": "Add",
        }
        for account, rate in accounts
    ]


def ensure_purchase_template(run, accounts, vat_on):
    import frappe

    name = run.full(PURCHASE)
    want_rows = purchase_rows(accounts)
    if not frappe.db.exists(PURCHASE_TEMPLATE, name):
        run.change(
            f"purchase tax template {name}: missing -> made, input VAT 15%, NHIL 2.5%, GETFund 2.5%"
            + (", default" if vat_on else ", disabled (VAT is off)")
        )
        if run.apply:
            frappe.get_doc(
                {
                    "doctype": PURCHASE_TEMPLATE,
                    "title": PURCHASE,
                    "company": run.company,
                    "is_default": 1 if vat_on else 0,
                    "disabled": 0 if vat_on else 1,
                    "taxes": want_rows,
                }
            ).insert()
        return name
    doc = frappe.get_doc(PURCHASE_TEMPLATE, name)
    have = sorted((r.account_head, float(r.rate), r.charge_type, r.add_deduct_tax) for r in doc.taxes)
    want = sorted((r["account_head"], float(r["rate"]), r["charge_type"], r["add_deduct_tax"]) for r in want_rows)
    changed = False
    if have != want:
        run.change(f"purchase tax template {name}: rows -> input VAT 15%, NHIL 2.5%, GETFund 2.5%")
        doc.set("taxes", want_rows)
        changed = True
    else:
        run.ok(f"purchase tax template {name}, rows")
    if vat_on and not doc.is_default and not doc.disabled:
        run.change(f"purchase tax template {name}, default: no -> yes")
        doc.is_default = 1
        changed = True
    if changed and run.apply:
        doc.save()
    return name


def ensure_internal_rules(run, exclusive, purchase):
    """Tax Rules for trade between the group's companies (ADR-0011)."""
    import frappe

    wanted = (
        ("Sales", "customer_group", "Customer Group", "sales_tax_template", exclusive),
        ("Purchase", "supplier_group", "Supplier Group", "purchase_tax_template", purchase),
    )
    for tax_type, group_field, group_doctype, template_field, template in wanted:
        if not frappe.db.exists(group_doctype, INTERNAL):
            run.note(
                f"tax rule for {group_doctype.lower()} {INTERNAL}",
                "no such group yet (business_companies.py makes it); no rule made",
            )
            continue
        filters = {"tax_type": tax_type, "company": run.company, group_field: INTERNAL}
        found = frappe.db.get_value("Tax Rule", filters, ["name", template_field], as_dict=True)
        if found and found.get(template_field) == template:
            run.ok(f"tax rule {found.name} ({tax_type}, {INTERNAL}, {template})")
            continue
        if found:
            run.note(f"tax rule {found.name} ({tax_type}, {INTERNAL})", f"names {found.get(template_field)}; left")
            continue
        run.change(f"tax rule: {tax_type}, {group_doctype.lower()} {INTERNAL}, {template}: missing -> made")
        if run.apply:
            frappe.get_doc(
                {"doctype": "Tax Rule", "tax_type": tax_type, "company": run.company, group_field: INTERNAL, template_field: template, "priority": 0}
            ).insert()


def company_tills(run):
    import frappe

    return {
        p.name: p.taxes_and_charges or ""
        for p in frappe.get_all(
            "POS Profile",
            filters={"company": run.company},
            fields=["name", "taxes_and_charges"],
        )
    }


def ensure_tills(run, inclusive, vat_on):
    for till, template in sorted(company_tills(run).items()):
        if template == inclusive:
            run.ok(f"till {till}, Taxes and Charges")
        elif template:
            run.note(
                f"till {till}, Taxes and Charges: {template}",
                "another template; left as it is",
            )
        elif not vat_on:
            run.ok(f"till {till}, Taxes and Charges: empty (VAT is off)")
        else:
            run.change(f"till {till}, Taxes and Charges: empty -> {inclusive}")
            if run.apply:
                set_value("POS Profile", till, "taxes_and_charges", inclusive)


def set_value(doctype, name, field, value):
    import frappe

    doc = frappe.get_doc(doctype, name)
    doc.set(field, value)
    doc.save()


def setup(run):
    vat_on = vat_is_on(run)
    accounts = ensure_accounts(run)
    exclusive = ensure_template(
        run, EXCLUSIVE, accounts, included=False, default=True, vat_on=vat_on
    )
    inclusive = ensure_template(
        run, INCLUSIVE, accounts, included=True, default=False, vat_on=vat_on
    )
    tidy_erpnext_own(run, accounts)
    ensure_rule(run, exclusive)
    ensure_tills(run, inclusive, vat_on)
    input_accounts = ensure_accounts(run, INPUT_TAXES)
    purchase = ensure_purchase_template(run, input_accounts, vat_on)
    ensure_internal_rules(run, exclusive, purchase)


def switch(run, vat):
    import frappe

    names = {"exclusive": run.full(EXCLUSIVE), "inclusive": run.full(INCLUSIVE)}
    templates = {}
    for key, name in names.items():
        if not frappe.db.exists(SALES_TEMPLATE, name):
            raise SystemExit(
                f"FAILED: no template {name}; run the set-up (without --vat) first. Nothing done."
            )
        values = frappe.db.get_value(
            SALES_TEMPLATE, name, ["disabled", "is_default"], as_dict=True
        )
        templates[key] = {
            "name": name,
            "disabled": int(values.disabled),
            "is_default": int(values.is_default),
        }
    plan = switch_plan(vat, templates, company_tills(run))
    purchase = run.full(PURCHASE)
    if frappe.db.exists(PURCHASE_TEMPLATE, purchase):
        p = frappe.db.get_value(PURCHASE_TEMPLATE, purchase, ["disabled", "is_default"], as_dict=True)
        if vat == "off":
            if p.is_default:
                plan.append((PURCHASE_TEMPLATE, purchase, "is_default", 0))
            if not p.disabled:
                plan.append((PURCHASE_TEMPLATE, purchase, "disabled", 1))
        else:
            if p.disabled:
                plan.append((PURCHASE_TEMPLATE, purchase, "disabled", 0))
            if not p.is_default:
                plan.append((PURCHASE_TEMPLATE, purchase, "is_default", 1))
    if not plan:
        run.ok(f"VAT for {run.company} is {vat}")
        return
    for doctype, name, field, value in plan:
        run.change(
            f"{doctype} {name}, {field}: -> {value if value != '' else '(empty)'}"
        )
        if run.apply:
            set_value(doctype, name, field, value)


# ---------------------------------------------------------------- main


def parse(argv):
    args, rest, flags = {}, [], set()
    it = iter(argv)
    for a in it:
        if a == "--apply":
            flags.add(a)
        elif a in ("--company", "--vat"):
            args[a] = next(it, "")
        elif a.startswith("--"):
            raise SystemExit(f"unknown option {a}\n{__doc__}")
        else:
            rest.append(a)
    if len(rest) != 1 or not args.get("--company"):
        raise SystemExit(__doc__)
    if args.get("--vat") not in (None, "on", "off"):
        raise SystemExit("--vat takes on or off")
    return rest[0], args["--company"], args.get("--vat"), "--apply" in flags


def main():
    site, company, vat, apply = parse(sys.argv[1:])
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    frappe.set_user("Administrator")
    run = Run(company, apply)
    try:
        if not frappe.db.exists("Company", company):
            raise SystemExit(f"FAILED: no company {company} on {site}; nothing done")
        run.abbr = frappe.get_cached_value("Company", company, "abbr")
        mode = "APPLY" if apply else "DRY RUN (reading only)"
        say(
            f"site {site}, company {company} ({run.abbr}), "
            + (f"VAT {vat}" if vat else "set-up")
            + f": {mode}"
        )
        try:
            switch(run, vat) if vat else setup(run)
        except SystemExit:
            frappe.db.rollback()
            raise
        except Exception as e:  # noqa: BLE001 - any failure: roll back and say so
            frappe.db.rollback()
            say(f"FAILED: {type(e).__name__}: {str(e)[:300]}")
            say("Nothing from this run was kept.")
            raise SystemExit(1) from None
        done = f"{run.changes} {'changes made' if apply else 'changes would be made'}"
        say(
            f"{'Applied' if apply else 'Dry run'}: {done}, {run.right} already right, {run.notes} notes."
        )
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
