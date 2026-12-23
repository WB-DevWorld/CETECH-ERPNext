"""Tidy Items that came in from elsewhere: Item Group, brand, active or disabled, and a first price.

Frank, 22 and 23 Dec 2026: the website's products are Items now. Some came without a usable group or
brand, some are disabled because they look like an Item already there, and some have no price. This
script writes what a person, or a checked list, decided for them.

It reads a CSV file (business data, never kept in this repository) with the column `item_code` and any of:

- `item_group`: a group's name, or a path such as "Hardware > Tools > Pliers": the last level of the
  path that exists here is used. It replaces only the group named by `--from-group` ("Uncategorized").
- `brand`: written only where the Item has none. A brand not there yet is made; capitals don't matter.
- `status`: `active` or `disabled`.
- `price`: a first price in the Item's own unit, in the price list named by `--price-list`.

An empty cell changes nothing. What it never does: overwrite a group or a brand somebody chose, change
or remove a price that is there, make an Item or a group, or touch stock, accounts or shops. Saving a
template does not copy its fields onto its variants; list the variants too.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/item_corrections.py <site> /path/to/list.csv            # dry run
        ../env/bin/python /path/to/item_corrections.py <site> /path/to/list.csv --apply

Options: --price-list "<name>" (needed when the list has prices); --from-group "<name>";
--created-from "YYYY-MM-DD HH:MM": leave alone every Item made before this moment.

Written 50 Items at a time, so other people can go on working. If one fails, that group of 50 is taken
back, the run stops and says so; run it again to go on, since what is done is left as it is.
Exit codes: 0 finished; 1 refused or stopped; 2 finished, with lines listed for a person.
"""

import csv
import sys
from datetime import datetime

COLUMNS = ("item_group", "brand", "status", "price")
STATUS = {"active": 0, "disabled": 1}
BATCH = 50


def say(text):
    print(text, flush=True)


def read_list(lines):
    """[{item_code, item_group, brand, status, price}] from the CSV's lines; None where a cell is empty."""
    reader = csv.DictReader(lines)
    names = set(reader.fieldnames or [])
    if "item_code" not in names or not names & set(COLUMNS):
        raise ValueError(f"the list needs the column item_code and at least one of {', '.join(COLUMNS)}")
    unknown = sorted(str(name) for name in names - {"item_code", *COLUMNS})
    if unknown:
        raise ValueError(f"unknown columns: {', '.join(unknown)}")
    rows, seen = [], set()
    for number, line in enumerate(reader, start=2):
        if None in line or None in line.values():
            raise ValueError(f"line {number} does not have as many cells as the first line")
        row = {key: line.get(key, "").strip() or None for key in ("item_code", *COLUMNS)}
        if not any(row.values()):
            continue
        code = row["item_code"]
        if not code:
            raise ValueError(f"line {number} has no item code")
        if code in seen:
            raise ValueError(f"line {number}: {code} is in the list twice")
        seen.add(code)
        if row["status"] and row["status"].lower() not in STATUS:
            raise ValueError(f"line {number}: the status is active or disabled, not {row['status']}")
        row["status"] = row["status"] and row["status"].lower()
        if row["price"]:
            row["price"] = read_price(row["price"], number)
        rows.append(row)
    if not rows:
        raise ValueError("the list is empty")
    return rows


def read_price(text, number):
    try:
        price = float(text)
    except ValueError:
        price = 0
    # "nan" and "inf" are floats too; a comma could be a thousand or a decimal, so it is refused.
    if not 0 < price < 10_000_000:
        raise ValueError(f"line {number}: {text} is not a price above 0, such as 1250.50")
    return price


def find_group(path, groups):
    """The last level of the path that is an Item Group here, or None. groups: {lower-case name: name}."""
    for part in reversed([part.strip() for part in path.split(" > ")]):
        if part.lower() in groups:
            return groups[part.lower()]
    return None


def plan(row, item, template, groups, brands, priced, from_group):
    """({what to write}, [what a person should know]) for one line of the list.

    item: the Item's name, item_group, brand, disabled, has_variants. template: "disabled" when its
    template is disabled here and stays so. brands: {lower-case name: name}. priced: its price, or None.
    """
    write, notes = {}, []
    if row["item_group"]:
        group = find_group(row["item_group"], groups)
        if not group:
            notes.append(f"no Item Group here fits {row['item_group']}")
        elif item["item_group"] == from_group and group != from_group:
            write["item_group"] = group
    if row["brand"] and not item["brand"]:
        write["brand"] = brands.get(row["brand"].lower(), row["brand"])
    if row["status"] and STATUS[row["status"]] != int(item["disabled"] or 0):
        if row["status"] == "active" and template == "disabled":
            notes.append("stays disabled: its template is disabled")
        else:
            write["disabled"] = STATUS[row["status"]]
    if row["price"]:
        if item["has_variants"]:
            notes.append("a template takes no price: give it to each variant")
        elif priced is None:
            write["price"] = row["price"]
        elif abs(priced - row["price"]) > 0.004:
            notes.append(f"already has the price {priced:g}, the list says {row['price']:g}: left as it is")
    return write, notes


def parse(argv):
    options = {"--price-list": None, "--from-group": "Uncategorized", "--created-from": None}
    args, apply, it = [], False, iter(argv)
    for arg in it:
        if arg == "--apply":
            apply = True
        elif arg in options:
            options[arg] = next(it, None)
            if not options[arg]:
                raise SystemExit(f"{arg} needs a value")
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    if len(args) != 2:
        raise SystemExit(
            "usage: item_corrections.py <site> <list.csv> [--price-list X] [--from-group X] [--created-from X] [--apply]"
        )
    created_from = options["--created-from"]
    if created_from:
        try:
            created_from = datetime.strptime(created_from, "%Y-%m-%d %H:%M")
        except ValueError:
            raise SystemExit('--created-from needs a moment such as "2026-12-22 23:00"') from None
    return args[0], args[1], apply, options["--price-list"], options["--from-group"], created_from


def write_item(frappe, item, write, price_list):
    fields = {key: value for key, value in write.items() if key != "price"}
    if fields:
        if fields.get("brand") and not frappe.db.exists("Brand", fields["brand"]):
            frappe.get_doc({"doctype": "Brand", "brand": fields["brand"]}).insert()
        doc = frappe.get_doc("Item", item["name"])
        doc.update(fields)
        # As in item_owners.py: saving a template must not copy its other fields onto its variants.
        doc.flags.dont_update_variants = True
        doc.save()
    if "price" in write:
        frappe.get_doc(
            {
                "doctype": "Item Price",
                "item_code": item["name"],
                "price_list": price_list,
                "uom": item["stock_uom"],
                "price_list_rate": write["price"],
            }
        ).insert()


def main(argv):
    site, path, apply, price_list, from_group, created_from = parse(argv)
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            rows = read_list(handle)
        if any(row["price"] for row in rows) and not price_list:
            raise ValueError("the list has prices, so it needs --price-list")
    except (OSError, ValueError) as error:
        say(f"FAILED: {error}; nothing written")
        return 1
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    done = 0
    try:
        frappe.set_user("Administrator")
        if price_list and not frappe.db.get_value("Price List", {"name": price_list, "selling": 1, "enabled": 1}):
            raise ValueError(f'there is no enabled selling price list "{price_list}"')
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}; lines in the list: {len(rows)}")
        items = {
            item.name: item
            for item in frappe.get_all(
                "Item",
                fields=["name", "item_group", "brand", "disabled", "has_variants", "variant_of", "stock_uom", "creation"],
            )
        }
        groups = {name.lower(): name for name in frappe.get_all("Item Group", pluck="name")}
        brands = {name.lower(): name for name in frappe.get_all("Brand", pluck="name")}
        prices = {}
        if price_list:
            for price in frappe.get_all(
                "Item Price", filters={"price_list": price_list}, fields=["item_code", "price_list_rate"], order_by="creation"
            ):
                prices.setdefault(price.item_code, price.price_list_rate)
        # Templates first, so that a variant can be made active in the same run as its template.
        rows.sort(key=lambda row: not (items.get(row["item_code"]) or {}).get("has_variants"))
        status = {row["item_code"]: row["status"] for row in rows}
        counts, listed, older, same = {}, [], 0, 0
        for row in rows:
            code = row["item_code"]
            item = items.get(code)
            if not item:
                listed.append(f"{code}: no Item has this code")
                continue
            if created_from and item.creation < created_from:
                older += 1
                continue
            parent = items.get(item.variant_of)
            template = None
            if parent and parent.disabled:
                in_scope = not created_from or parent.creation >= created_from
                template = None if in_scope and status.get(parent.name) == "active" else "disabled"
            write, notes = plan(row, item, template, groups, brands, prices.get(code), from_group)
            listed += [f"{code}: {note}" for note in notes]
            if not write:
                same += 1
                continue
            if write.get("brand") and write["brand"].lower() not in brands:
                brands[write["brand"].lower()] = write["brand"]
                counts["brand made"] = counts.get("brand made", 0) + 1
            for key in write:
                counts[key] = counts.get(key, 0) + 1
            if apply:
                write_item(frappe, item, write, price_list)
                done += 1
                if done % BATCH == 0:
                    frappe.db.commit()
        if apply:
            frappe.db.commit()
        verb = "written" if apply else "would be written"
        for key, label in (
            ("item_group", "Item Groups"),
            ("brand", "brands"),
            ("disabled", "active or disabled"),
            ("price", "prices"),
            ("brand made", "new Brand records"),
        ):
            say(f"{label}: {counts.get(key, 0)} {verb}")
        say(f"Lines with nothing to write: {same}")
        if created_from:
            say(f"Items made before {created_from:%Y-%m-%d %H:%M}, left alone: {older}")
        for line in listed:
            say(f"LISTED: {line}")
        say("Written." if apply else "Nothing was written.")
        return 2 if listed else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it
        frappe.db.rollback()
        kept = done - done % BATCH
        say(f"STOPPED: {error}; {kept} Items were written before this" if kept else f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.db.rollback()
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
