"""Give Items that have none their shop: the Selling Cost Center in their Item Defaults.

Frank, 18 Dec 2026: every Item has the cost centre of its shop or business, and on 22 Dec that the
rule (PIM Settings, "Every Item Needs a Shop or Business Cost Centre") should be on. With the rule
on, an Item without one cannot be saved, so the Items already there are filled first, with this.

It reads a list checked by a person (a CSV file, never kept in this repository) with the columns:

- `item_code`: an Item, or a template. A template's shop goes to its enabled variants too.
- `shop`: the cost centre's name without the company, such as "Paint Shop".
- `replaces` (may be empty or left out): correct a choice made earlier. Items that have exactly this
  shop get the new one.

What is written, and what is not:

1. A shop already on an Item is kept, unless it is the one named in `replaces`.
2. The shop goes on the Item's row for its owner ("Owning business"). When the owner is another
   company than `--company`, that has no shops, the Item gets the owner's own Default Cost Center.
3. Nothing else changes: no price, stock, account or warehouse. Disabled Items are left.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/item_shops.py <site> /path/to/list.csv            # dry run
        ../env/bin/python /path/to/item_shops.py <site> /path/to/list.csv --apply

Option: --company "<company>" whose shops the list names (default CETECH Ghana). A second run changes
nothing. All or nothing: one failure and no Item is written. Exit codes: 0 finished, and every enabled
Item has a shop; 1 refused or failed, nothing written; 2 finished with Items listed for a person.
"""

import csv
import sys

OWNER_FIELD = "owning_company"
COMPANY = "CETECH Ghana"


def say(text):
    print(text, flush=True)


def read_list(lines):
    """{item code: (shop, replaces or None)} from the CSV's lines. Raises ValueError in plain words."""
    reader = csv.DictReader(lines)
    if not {"item_code", "shop"} <= set(reader.fieldnames or []):
        raise ValueError("the list needs the columns item_code and shop")
    chosen = {}
    for number, row in enumerate(reader, start=2):
        code, shop, replaces = ((row.get(key) or "").strip() for key in ("item_code", "shop", "replaces"))
        if not code and not shop:
            continue
        if not code or not shop:
            raise ValueError(f"line {number} needs both an item code and a shop")
        if code in chosen:
            raise ValueError(f"line {number}: {code} is in the list twice")
        chosen[code] = (shop, replaces or None)
    if not chosen:
        raise ValueError("the list is empty")
    return chosen


def plan_item(have, wanted, replaces):
    """The cost centre to write, or None to leave the Item. have: its cost centres now, in any company."""
    have = {centre for centre in have if centre}
    if not have:
        return wanted
    if replaces and have == {replaces} and replaces != wanted:
        return wanted
    return None


def parse(argv):
    args, apply, company = [], False, COMPANY
    it = iter(argv)
    for arg in it:
        if arg == "--apply":
            apply = True
        elif arg == "--company":
            company = next(it, None)
            if not company:
                raise SystemExit("--company needs a value")
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    if len(args) != 2:
        raise SystemExit("usage: item_shops.py <site> <list.csv> [--company X] [--apply]")
    return args[0], args[1], apply, company


def find_centres(frappe, company, chosen):
    """{shop name: Cost Center} for every shop the list names. Raises ValueError for one that is not there."""
    centres = {}
    for shop in sorted({name for pair in chosen.values() for name in pair if name}):
        found = frappe.get_all(
            "Cost Center", filters={"company": company, "cost_center_name": shop, "is_group": 0, "disabled": 0}, pluck="name"
        )
        if len(found) != 1:
            raise ValueError(f'{company} has no single enabled cost centre called "{shop}"')
        centres[shop] = found[0]
    return centres


def main(argv):
    site, path, apply, company = parse(argv)
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            chosen = read_list(handle)
    except (OSError, ValueError) as error:
        say(f"FAILED: {error}; nothing written")
        return 1
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    try:
        if not frappe.get_meta("Item").has_field(OWNER_FIELD):
            raise ValueError('Items have no "Owning business" yet: run ../receipts/receipt_templates.py first')
        centres = find_centres(frappe, company, chosen)
        own_default = dict(frappe.get_all("Company", fields=["name", "cost_center"], as_list=True))
        items = {
            item.name: item
            for item in frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "variant_of", OWNER_FIELD], order_by="name")
        }
        have = {}
        for row in frappe.get_all("Item Default", filters={"parenttype": "Item"}, fields=["parent", "selling_cost_center"]):
            if row.selling_cost_center:
                have.setdefault(row.parent, set()).add(row.selling_cost_center)
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}; shops of {company}; lines in the list: {len(chosen)}")

        listed = [f"{code}: in the list, but no enabled Item has this code" for code in chosen if code not in items]
        written, kept = {}, 0
        for code, item in items.items():
            choice = chosen.get(code) or chosen.get(item.variant_of)
            if not choice:
                continue
            owner = item.get(OWNER_FIELD) or company
            wanted, replaces = centres[choice[0]], centres.get(choice[1])
            if owner != company:
                wanted, replaces = own_default.get(owner), None
                if not wanted:
                    listed.append(f"{code}: its owner {owner} has no Default Cost Center")
                    continue
            centre = plan_item(have.get(code, set()), wanted, replaces)
            if not centre:
                kept += 1
                continue
            written[centre] = written.get(centre, 0) + 1
            have[code] = {centre}
            if apply:
                doc = frappe.get_doc("Item", code)
                row = next((r for r in doc.item_defaults if r.company == owner), None)
                if not row:
                    row = doc.append("item_defaults", {"company": owner})
                row.selling_cost_center = centre
                doc.flags.ignore_permissions = True
                # As in item_owners.py: saving a template must not copy its other fields onto its variants.
                doc.flags.dont_update_variants = True
                doc.save()
        for centre, count in sorted(written.items()):
            say(f"{centre}: {'given' if apply else 'would be given'} to {count} Items")
        say(f"Items of the list left as they are: {kept}")
        without = [code for code in items if not have.get(code)]
        say(f"Enabled Items still without a shop: {len(without)}")
        listed += [f"{code}: no shop, and not in the list" for code in without if code not in chosen]
        for line in listed:
            say(f"LISTED: {line}")
        if apply:
            frappe.db.commit()
            say("Written.")
        else:
            frappe.db.rollback()
            say("Nothing was written.")
        return 2 if listed or without else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
