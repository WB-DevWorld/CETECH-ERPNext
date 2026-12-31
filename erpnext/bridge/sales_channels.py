"""Sales Channel: where a customer placed the order, as a tag in ERPNext's accounts (Frank, 19 Dec 2026).

The cost centre stays the shop or business that earns the sale (from the Item's Selling Cost Center).
Where the order was placed is a separate tag: an ERPNext accounting dimension on the store app's
record type Sales Channel. Channels: Shop till, Desk, CETECH web store, Matlao app, CETECH Woo.
A channel is a storefront, never a platform (Frank, 20 Dec 2026: the WooCommerce shop is "CETECH Woo",
and more WooCommerce storefronts will follow: staff add one Sales Channel for each and choose it on its
Store Connection). A site that still has the channel "WooCommerce" from the first run has it renamed
to "CETECH Woo" (every entry that carries it follows). The platform is a separate field, made by
`order_tags.py`. See cetech_commerce_bridge `docs/SALES_CHANNELS.md`.

Run from the bench's `sites` folder, as plain Python (never with bench console):

        ../env/bin/python /path/to/sales_channels.py <site>                 # dry run
        ../env/bin/python /path/to/sales_channels.py <site> --apply
        ../env/bin/python /path/to/sales_channels.py <site> --mandatory     # after the trial only

Without --apply it only reads, and says what it would change. With --apply it writes, in one go: if a
step fails, nothing is kept. A second run changes nothing.

Steps:
  1. the five Sales Channel records (renaming "WooCommerce" to "CETECH Woo") (needs the store app with Sales Channel, cetech_commerce_bridge
     after 0.15.2);
  2. the accounting dimension on Sales Channel, required on no entry. ERPNext adds its box to about
     fifty record types in the background after the run is written: run again a minute later for
     step 3;
  3. each enabled till (POS Profile) with no Sales Channel gets "Shop till". Another value is left as it
     is. ERPNext does not copy it to the sale: the store app does, from the release after 0.29.0
     (its PR 139). Before that release till sales carry no channel, and --mandatory would stop the till.

--mandatory (Frank: only after a one-week trial on staging): also, for each company, an Accounting
Dimension Filter that makes Sales Channel mandatory on the company's income accounts (every account
that is not a group under the group holding the company's Default Income Account), so no sale is
booked without a channel. Purchases and shared costs are not touched.

Nothing here prints a password, a key, an account number or a customer's details.
"""

import sys

CHANNEL = "Sales Channel"
CHANNELS = ("Shop till", "Desk", "CETECH web store", "Matlao app", "CETECH Woo")
RENAMED = {"WooCommerce": "CETECH Woo"}  # 19 Dec name -> 20 Dec name (a platform is not a storefront)
TILL = "Shop till"
DIMENSION = "Accounting Dimension"
FILTER = "Accounting Dimension Filter"


def say(text):
    print(text, flush=True)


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


def channels_to_make(have):
    """The channels of CHANNELS not in `have` (names compared with spaces tidied, capitals counted)."""
    tidy = {" ".join(name.split()) for name in have}
    return [name for name in CHANNELS if name not in tidy]


def till_plan(tills, field):
    """``[(till, value now, what to do)]``: "set" for an empty till, "ok" for Shop till, "leave" else."""
    plan = []
    for till, value in sorted(tills.items()):
        if not value:
            plan.append((till, value, "set"))
        elif value == TILL:
            plan.append((till, value, "ok"))
        else:
            plan.append((till, value, "leave"))
    return plan


def renames(have):
    """``[(old, new)]``: channels of the first run to rename, when the new name is not taken yet."""
    tidy = {" ".join(name.split()) for name in have}
    return [(old, new) for old, new in RENAMED.items() if old in tidy and new not in tidy]


def accounts_to_require(income_accounts, already):
    """The income accounts still to be made mandatory, in order, leaving those a filter already has."""
    return [account for account in sorted(income_accounts) if account not in already]


# ---------------------------------------------------------------- steps on the site


def ensure_channels(run):
    import frappe

    have = frappe.get_all(CHANNEL, pluck="name")
    for old, new in renames(have):
        run.change(f"Sales Channel {old}: renamed -> {new} (a storefront, not a platform)")
        if run.apply:
            frappe.rename_doc(CHANNEL, old, new, force=True)
            frappe.db.set_value(CHANNEL, new, "channel_name", new)
        have = [new if name == old else name for name in have]
    missing = channels_to_make(have)
    for name in CHANNELS:
        if name in missing:
            run.change(f"Sales Channel {name}: missing -> made")
            if run.apply:
                frappe.get_doc({"doctype": CHANNEL, "channel_name": name}).insert()
        else:
            run.ok(f"Sales Channel {name}")
    extra = sorted(set(have) - set(CHANNELS))
    if extra:
        run.note(f"other Sales Channels: {', '.join(extra)}", "kept as they are")


def ensure_dimension(run):
    import frappe

    found = frappe.db.get_value(
        DIMENSION, {"document_type": CHANNEL}, ["name", "disabled", "fieldname"], as_dict=True
    )
    if not found:
        run.change("accounting dimension Sales Channel: missing -> made, required on no entry")
        if run.apply:
            frappe.get_doc({"doctype": DIMENSION, "document_type": CHANNEL, "label": CHANNEL}).insert()
        return None
    if found.disabled:
        run.change("accounting dimension Sales Channel: switched off -> on")
        if run.apply:
            doc = frappe.get_doc(DIMENSION, found.name)
            doc.disabled = 0
            doc.save()
    else:
        run.ok("accounting dimension Sales Channel")
    return found.fieldname


def ensure_tills(run, field):
    import frappe

    if not field or not frappe.get_meta("POS Profile").has_field(field):
        run.note(
            "tills (POS Profile), Sales Channel",
            "ERPNext has not added the box to POS Profile yet; run again in a minute",
        )
        return
    tills = {
        p.name: p.get(field) or ""
        for p in frappe.get_all("POS Profile", filters={"disabled": 0}, fields=["name", field])
    }
    if not tills:
        run.note("tills (POS Profile)", "none enabled")
    for till, value, what in till_plan(tills, field):
        if what == "ok":
            run.ok(f"till {till}, Sales Channel {TILL}")
        elif what == "leave":
            run.note(f"till {till}, Sales Channel {value}", "another channel; left as it is")
        else:
            run.change(f"till {till}, Sales Channel: empty -> {TILL}")
            if run.apply:
                doc = frappe.get_doc("POS Profile", till)
                doc.set(field, TILL)
                doc.save()


def income_accounts(company):
    import frappe

    default = frappe.get_cached_value("Company", company, "default_income_account")
    if not default:
        return []
    group = frappe.db.get_value("Account", default, "parent_account")
    if not group:
        return [default]
    lft, rgt = frappe.db.get_value("Account", group, ["lft", "rgt"])
    return frappe.get_all(
        "Account",
        filters={"company": company, "is_group": 0, "lft": [">", lft], "rgt": ["<", rgt]},
        pluck="name",
    )


def ensure_mandatory(run):
    import frappe

    for company in sorted(frappe.get_all("Company", pluck="name")):
        accounts = income_accounts(company)
        if not accounts:
            run.note(f"{company}: Sales Channel mandatory", "no Default Income Account; nothing done")
            continue
        names = frappe.get_all(
            FILTER, filters={"accounting_dimension": CHANNEL, "company": company}, pluck="name"
        )
        already = set(
            frappe.get_all(
                "Applicable On Account",
                filters={"parenttype": FILTER, "parent": ["in", names or [""]], "is_mandatory": 1},
                pluck="applicable_on_account",
            )
        )
        todo = accounts_to_require(accounts, already)
        if not todo:
            run.ok(f"{company}: Sales Channel mandatory on {len(accounts)} income accounts")
            continue
        run.change(f"{company}: Sales Channel mandatory on {', '.join(todo)}")
        if not run.apply:
            continue
        if names:
            doc = frappe.get_doc(FILTER, names[0])
            for account in todo:
                doc.append("accounts", {"applicable_on_account": account, "is_mandatory": 1})
            doc.save()
        else:
            frappe.get_doc(
                {
                    "doctype": FILTER,
                    "accounting_dimension": CHANNEL,
                    "company": company,
                    "apply_restriction_on_values": 0,
                    "allow_or_restrict": "Restrict",
                    "accounts": [{"applicable_on_account": a, "is_mandatory": 1} for a in todo],
                }
            ).insert()


def run_all(run, mandatory):
    import frappe

    if not frappe.db.exists("DocType", CHANNEL):
        raise SystemExit(
            "FAILED: this site's store app has no Sales Channel yet (cetech_commerce_bridge after "
            "0.15.2 is needed); nothing done"
        )
    say("Sales Channel records")
    ensure_channels(run)
    say("The Sales Channel tag in ERPNext's accounts")
    field = ensure_dimension(run)
    say("Tills")
    ensure_tills(run, field)
    if mandatory:
        say("Sales Channel mandatory on income accounts")
        ensure_mandatory(run)


def parse(argv):
    flags, rest = set(), []
    for a in argv:
        if a in ("--apply", "--mandatory"):
            flags.add(a)
        elif a.startswith("--"):
            raise SystemExit(f"unknown option {a}\n{__doc__}")
        else:
            rest.append(a)
    if len(rest) != 1:
        raise SystemExit(__doc__)
    return rest[0], "--apply" in flags, "--mandatory" in flags


def main():
    site, apply, mandatory = parse(sys.argv[1:])
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    frappe.set_user("Administrator")
    run = Run(apply)
    try:
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
        try:
            run_all(run, mandatory)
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
