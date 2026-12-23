"""PIM first: check that a site is ready for the PIM to make the ERPNext Items, and switch it on.

Frank, 22 Dec 2026: the PIM fills an Item's shop cost centre, the rule "Every Item Needs a Shop or
Business Cost Centre" is on, and products start in the PIM, which makes the Item. This sets the PIM
Settings for that, in one go, and only where the site is ready.

It stops, and writes nothing, while one of these is true:

- the PIM is too old to fill the cost centre (0.27.0 is the first that also uses the stock unit below);
- an enabled Item has no shop or business that counts: with the rule on it could not be saved any
  more. Fill them first with ../companies/item_shops.py;
- the stock unit, the item group or the owning business for new Items is missing, switched off, or
  (the item group) a group.

It lists for a person, and goes on:

- product families in use with no shop of their own: staff are asked for the shop on each product;
- a stock unit that allows part of a unit ("Must be Whole Number" is not ticked).

What it writes: PIM Settings only. No Item, price, stock, cost or account.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/pim_first.py <site> --unit Pieces            # dry run
        ../env/bin/python /path/to/pim_first.py <site> --unit Pieces --apply
        ../env/bin/python /path/to/pim_first.py <site> --off --apply            # both switches off again

Options: --unit, --item-group and --owner name what new Items get; left out, what PIM Settings already
has is kept. "Editors Too" is never changed here: it is shown. A second run changes nothing. Exit codes:
0 finished; 1 not ready or failed, nothing written; 2 finished with lines listed for a person.
"""

import sys

SETTINGS = "PIM Settings"
RULE = "items_need_cost_centre"
MAKES = "make_erp_items"
EDITORS = "editors_make_erp_items"
CHOICE = "shop_cost_centre"
OLDEST = (0, 27, 0)
SHOWN = 20
# option -> field of PIM Settings
CHOICES = {"--unit": "new_item_stock_uom", "--item-group": "new_item_group", "--owner": "default_owning_business"}


def say(text):
    print(text, flush=True)


def parse(argv):
    args, chosen, apply, off = [], {}, False, False
    it = iter(argv)
    for arg in it:
        if arg == "--apply":
            apply = True
        elif arg == "--off":
            off = True
        elif arg in CHOICES:
            value = next(it, None)
            if not value or value.startswith("--"):
                raise SystemExit(f"{arg} needs a value")
            chosen[CHOICES[arg]] = value
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    if len(args) != 1 or (off and chosen):
        raise SystemExit("usage: pim_first.py <site> [--unit X] [--item-group X] [--owner X] [--apply], or <site> --off [--apply]")
    return args[0], chosen, apply, off


def version(text):
    """(0, 27, 0) from "0.27.0"; anything after the numbers is left out."""
    numbers = []
    for part in str(text).split(".")[:3]:
        digits = ""
        for char in part:
            if not char.isdigit():
                break
            digits += char
        numbers.append(int(digits or 0))
    return tuple(numbers + [0] * (3 - len(numbers)))


def without_a_shop(items, rows, why_not):
    """The Items none of whose (company, cost centre) rows counts. why_not(centre, company): a reason or None."""
    answers, good = {}, set()
    for row in rows:
        pair = (row["selling_cost_center"], row["company"])
        if not pair[0] or row["parent"] in good:
            continue
        if pair not in answers:
            answers[pair] = why_not(*pair)
        if answers[pair] is None:
            good.add(row["parent"])
    return [item for item in items if item not in good]


def shorten(names):
    names = list(names)
    more = len(names) - SHOWN
    return ", ".join(names[:SHOWN]) + (f" and {more} more" if more > 0 else "")


def problems(frappe, wanted, why_not):
    """Why the site is not ready, one plain sentence each."""
    found = []
    items = frappe.get_all("Item", filters={"disabled": 0}, pluck="name", order_by="name")
    rows = frappe.get_all("Item Default", filters={"parenttype": "Item"}, fields=["parent", "company", "selling_cost_center"])
    bare = without_a_shop(items, rows, why_not)
    say(f"enabled Items: {len(items)}; with no shop or business that counts: {len(bare)}")
    if bare:
        found.append(f"{len(bare)} enabled Items have no shop or business that counts: {shorten(bare)}")
    unit, group, owner = (wanted[CHOICES[key]] for key in ("--unit", "--item-group", "--owner"))
    if not unit:
        found.append("no stock unit for new Items: name one with --unit")
    elif not frappe.db.get_value("UOM", unit, "enabled"):
        found.append(f'the stock unit "{unit}" is not there or is switched off')
    if group and frappe.db.get_value("Item Group", group, "is_group") != 0:
        found.append(f'the item group "{group}" is not there, or is a group of groups')
    if not group:
        bare_families = frappe.get_all("PIM Product Family", filters={"erp_item_group": ["is", "not set"]}, pluck="name")
        if bare_families:
            found.append("no item group for new Items, and these product families have none: " + shorten(bare_families))
    if owner and not frappe.db.exists("Company", owner):
        found.append(f'there is no company "{owner}"')
    if not owner and frappe.get_meta("Item").has_field("owning_company"):
        found.append("no owning business for new Items: name one with --owner")
    return found


def for_a_person(frappe, wanted):
    lines = []
    used = set(frappe.get_all("PIM Product Model", pluck="product_family", distinct=True))
    families = frappe.get_all("PIM Product Family", filters={CHOICE: ["is", "not set"]}, pluck="name")
    bare = sorted(used & set(families))
    if bare:
        lines.append(f"{len(bare)} product families in use have no shop, so each product is asked for one: {shorten(bare)}")
    unit = wanted[CHOICES["--unit"]]
    if not frappe.db.get_value("UOM", unit, "must_be_whole_number"):
        lines.append(f'the unit "{unit}" allows part of a unit, such as 0.5: tick Must be Whole Number on it if that is wrong')
    return lines


def main(argv):
    site, chosen, apply, off = parse(argv)
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    try:
        meta = frappe.get_meta(SETTINGS)
        missing = [field for field in (RULE, MAKES, *CHOICES.values()) if not meta.has_field(field)]
        from cetech_pim import __version__ as pim

        if missing or version(pim) < OLDEST:
            raise ValueError(f"the PIM here is {pim}; it must be {'.'.join(map(str, OLDEST))} or later")
        doc = frappe.get_doc(SETTINGS)
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}; PIM {pim}")
        listed = []
        if off:
            wanted = {RULE: 0, MAKES: 0}
        else:
            wanted = {field: chosen.get(field) or doc.get(field) for field in CHOICES.values()}
            from cetech_pim.services.item_cost_centre import why_not_a_shop

            stop = problems(frappe, wanted, why_not_a_shop)
            if stop:
                for line in stop:
                    say(f"NOT READY: {line}")
                say("Nothing was written.")
                return 1
            listed = for_a_person(frappe, wanted)
            wanted.update({RULE: 1, MAKES: 1})
        changes = 0
        for field, value in wanted.items():
            now = doc.get(field)
            same = int(now or 0) == value if isinstance(value, int) else (now or None) == (value or None)
            label = meta.get_label(field)
            if same:
                say(f"already right: {label} = {now or 0 if isinstance(value, int) else now}")
                continue
            changes += 1
            say(f"{'changed' if apply else 'would change'}: {label}: {now or '(empty)'} -> {value}")
            doc.set(field, value)
        say(f"left as it is: {meta.get_label(EDITORS)} = {doc.get(EDITORS) or 0}")
        for line in listed:
            say(f"LISTED: {line}")
        if apply and changes:
            doc.flags.ignore_permissions = True
            doc.save()
            frappe.db.commit()
        else:
            frappe.db.rollback()
        say(f"{changes} changes. " + ("Written." if apply and changes else "Nothing was written."))
        return 2 if listed else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
