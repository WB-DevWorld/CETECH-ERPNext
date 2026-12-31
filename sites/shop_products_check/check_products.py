"""Would an order for each product a WooCommerce shop sells find its stock item in ERPNext? Reads only.

The store app finds the Item of an order line by the line's SKU. Before the first real order is read, this
says for every product and choice that a visitor of the shop can buy what would happen: a draft Sales Order,
or an order that waits for a person, and why.

    ../env/bin/python -W ignore check_products.py <site> <the shop's product export.csv> [--list <file.csv>]

Run from the bench's `sites` folder. The export is WooCommerce's own (Products, Export, all columns, all
types). Nothing is written on the site and nothing is asked of the shop. The list names each product that
would stop, with the reason; without --list only the counts are shown.

Exit code 0: every product a visitor can buy finds an Item that ERPNext sells. 1: some do not.
"""

import argparse
import csv
import sys
from collections import Counter, defaultdict

FINE = "found"
NO_SKU = "no SKU at the shop"
NO_ITEM = "no Item in ERPNext with this code"
SWITCHED_OFF = "the Item is switched off"
TEMPLATE = "the Item is a template: an order needs one of its versions"
NOT_SOLD = "the Item is not for selling"
ANOTHER = "the Item with this code is another product"
REASONS = (NO_SKU, NO_ITEM, SWITCHED_OFF, TEMPLATE, NOT_SOLD, ANOTHER)


def read_export(path):
    csv.field_size_limit(sys.maxsize)
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    missing = {"ID", "Type", "SKU", "Name", "Published", "Parent", "Regular price", "In stock?"} - set(rows[0] if rows else ())
    if missing:
        sys.exit(f"This is not WooCommerce's product export with all columns. Missing: {', '.join(sorted(missing))}")
    return rows


def buyable(rows):
    """The rows a visitor can put in a basket: published, with a price, in stock or on backorder; a choice only
    when its product is published too. Each with the SKU its order line would carry: a choice without a SKU of
    its own carries its product's."""
    by_number = {row["ID"]: row for row in rows}
    by_sku = {row["SKU"].strip(): row for row in rows if row["SKU"].strip()}
    for row in rows:
        kinds = {kind.strip() for kind in row["Type"].split(",")}
        if kinds & {"variable", "grouped", "external"} or row["Published"].strip() != "1":
            continue
        if not row["Regular price"].strip() or row["In stock?"].strip() not in ("1", "backorder"):
            continue
        sku, parent = row["SKU"].strip(), None
        if "variation" in kinds:
            name = row["Parent"].strip()
            parent = by_number.get(name[3:]) if name.startswith("id:") else by_sku.get(name)
            if not parent or parent["Published"].strip() != "1":
                continue
            sku = sku or parent["SKU"].strip()
        yield row, sku


def judge(sku, item, renamed):
    """Why an order line with this SKU would stop, or FINE. ``item``: the Item with that code, or None."""
    if not sku:
        return NO_SKU
    if not item:
        return NO_ITEM
    if renamed:
        return ANOTHER
    if item.disabled:
        return SWITCHED_OFF
    if item.has_variants:
        return TEMPLATE
    return FINE if item.is_sales_item else NOT_SOLD


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site")
    parser.add_argument("export")
    parser.add_argument("--list", help="write the products that would stop to this file")
    parser.add_argument("--renamed", default="-WEB", help="what the loading of the shop's products put behind a code that was taken already by another product (default %(default)s)")
    args = parser.parse_args()
    rows = list(buyable(read_export(args.export)))

    import frappe

    frappe.init(site=args.site)
    frappe.connect()
    items = {
        row.name.lower(): row
        for row in frappe.get_all("Item", fields=["name", "item_name", "disabled", "has_variants", "is_sales_item"], limit=0)
    }
    stocked = {row[0].lower() for row in frappe.db.sql("select distinct item_code from tabBin where actual_qty > 0")}
    counts, stops, places = Counter(), [], defaultdict(set)
    for row, sku in rows:
        item = items.get(sku.lower())
        why = judge(sku, item, f"{sku}{args.renamed}".lower() in items)
        counts[why] += 1
        places[sku].add(row["ID"])
        if why == FINE:
            counts["with stock"] += sku.lower() in stocked
        else:
            stops.append((row["ID"], sku, row["Name"], why, item.name if item else "", item.item_name if item else ""))
    frappe.destroy()

    print(f"Products and choices a visitor can buy: {len(rows)}")
    print(f"  An order finds its Item: {counts[FINE]} (of these with stock in ERPNext, so that a Delivery Note can be made: {counts['with stock']})")
    print(f"  An order would stop:     {len(stops)}")
    for why in REASONS:
        if counts[why]:
            print(f"    {counts[why]:5}  {why}")
    shared = [sku for sku, numbers in places.items() if sku and len(numbers) > 1]
    if shared:
        print(f"  One SKU stands on several products or choices: {len(shared)}. Their orders all book the same Item.")
    if args.list:
        with open(args.list, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Number at the shop", "SKU on the order", "Name at the shop", "Why it stops", "Item", "Item's name"])
            writer.writerows(sorted(stops, key=lambda stop: (REASONS.index(stop[3]), stop[2])))
        print(f"  Written: {args.list}")
    sys.exit(1 if stops else 0)


if __name__ == "__main__":
    main()
