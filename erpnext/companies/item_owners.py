"""Every Item belongs to a business, and has its defaults for that business and for the shop (ADR-0011).

Frank, 20 Dec 2026: "all the items or products that you copied from the old production erpnext to the
new product erpnext belong to CETECH Ghana", and the shop (Consolidated Businesses) sells CETECH
Ghana's goods too. For each Item this script:

1. **Owning business**: an Item with none gets the owner given (default CETECH Ghana). An owner
   already set is never changed (staff set KingSales, FLAIROC ... on their items). `--only` limits
   it to some Item codes, `--item-group` to one item group and the groups under it.
2. **Item Defaults for the owner**: a row for the owning company, when missing, with its stores
   warehouse ("Stores - <abbr>") as Default Warehouse. A row already there is completed, never
   overwritten: only empty boxes are filled.
3. **Item Defaults for the shop**: the same for the shop company, with "Stores - <shop abbr>" as
   Default Warehouse and the owner's internal Supplier (made by business_companies.py) as Default
   Supplier, so the shop's Purchase Orders and Purchase Invoices for that Item go to the owner.
   Not done for the shop's own Items (owner = shop).

No cost centre is chosen: which shop or business earns a sale is the Item's Selling Cost Center,
filled by staff or the PIM (PIM Settings switch "Every Item Needs a Shop or Business Cost Centre").
No price, stock or account is touched. Disabled Items are left.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/item_owners.py <site>                      # dry run
        ../env/bin/python /path/to/item_owners.py <site> --apply
        ../env/bin/python /path/to/item_owners.py <site> --owner KingSales --only PIM-000123,PIM-000124 --apply

Options: --owner "<company>" (default CETECH Ghana); --shop "<company>" (default Consolidated
Businesses); --only <codes, comma separated>; --item-group "<group>". Run it again after new Items
are made: a second run changes nothing that is right. Needs the field "Owning business" on Item
(`../receipts/receipt_templates.py`). Exit codes: 0 finished; 1 refused or failed, nothing written;
2 finished with Items listed for a person.
"""

import sys

OWNER_FIELD = "owning_company"
OWNER = "CETECH Ghana"
SHOP = "Consolidated Businesses"


def say(text):
    print(text, flush=True)


def stores(abbr):
    return f"Stores - {abbr}"


def plan_item(item, owner_now, rows, owner, shop, warehouses, suppliers):
    """What to do for one Item. rows: {company: {"default_warehouse": .., "default_supplier": ..}}.
    warehouses: {company: stores warehouse or None}; suppliers: {owner company: internal Supplier or None}.

    Returns (new owner or None, {company: {field: value}} rows to add or complete, [notes])."""
    notes = []
    new_owner = None if owner_now else owner
    owner_is = owner_now or owner
    wanted = {owner_is: {"default_warehouse": warehouses.get(owner_is)}}
    if owner_is != shop:
        wanted[shop] = {"default_warehouse": warehouses.get(shop), "default_supplier": suppliers.get(owner_is)}
    changes = {}
    for company, values in wanted.items():
        have = rows.get(company) or {}
        todo = {}
        for field, value in values.items():
            if have.get(field):
                continue
            if not value:
                notes.append(f"{company}: no {field.replace('default_', '').replace('_', ' ')} to give")
                continue
            todo[field] = value
        if todo or company not in rows:
            changes[company] = todo
    return new_owner, changes, notes


def parse(argv):
    args, apply, owner, shop, only, group = [], False, OWNER, SHOP, None, None
    it = iter(argv)
    for arg in it:
        try:
            if arg == "--apply":
                apply = True
            elif arg == "--owner":
                owner = next(it)
            elif arg == "--shop":
                shop = next(it)
            elif arg == "--only":
                only = sorted({code.strip() for code in next(it).split(",") if code.strip()})
            elif arg == "--item-group":
                group = next(it)
            elif arg.startswith("--"):
                raise SystemExit(f"unknown option {arg}")
            else:
                args.append(arg)
        except StopIteration as error:
            raise SystemExit(f"{arg} needs a value") from error
    if len(args) != 1:
        raise SystemExit("usage: item_owners.py <site> [--owner X] [--shop X] [--only A,B] [--item-group G] [--apply]")
    return args[0], apply, owner, shop, only, group


def main(argv):
    site, apply, owner, shop, only, group = parse(argv)
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    try:
        if not frappe.get_meta("Item").has_field(OWNER_FIELD):
            say('FAILED: Items have no "Owning business" yet: run ../receipts/receipt_templates.py first; nothing written')
            return 1
        for company in (owner, shop):
            if not frappe.db.exists("Company", company):
                say(f"FAILED: no company {company}; nothing written")
                return 1
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}; owner for Items with none: {owner}; shop: {shop}")
        companies = frappe.get_all("Company", fields=["name", "abbr"])
        warehouses = {
            c.name: stores(c.abbr) if frappe.db.exists("Warehouse", {"name": stores(c.abbr), "is_group": 0}) else None
            for c in companies
        }
        suppliers = {}
        for c in companies:
            names = frappe.get_all(
                "Supplier", filters={"is_internal_supplier": 1, "represents_company": c.name, "disabled": 0}, pluck="name"
            )
            allowed = [
                n for n in names if frappe.db.exists("Allowed To Transact With", {"parenttype": "Supplier", "parent": n, "company": shop})
            ]
            suppliers[c.name] = allowed[0] if allowed else None
        filters = {"disabled": 0}
        if only:
            filters["name"] = ["in", only]
        if group:
            lft, rgt = frappe.db.get_value("Item Group", group, ["lft", "rgt"]) or (None, None)
            if lft is None:
                say(f"FAILED: no item group {group}; nothing written")
                return 1
            filters["item_group"] = ["in", frappe.get_all("Item Group", filters={"lft": [">=", lft], "rgt": ["<=", rgt]}, pluck="name")]
        items = frappe.get_all("Item", filters=filters, fields=["name", OWNER_FIELD], order_by="name")
        defaults = {}
        for row in frappe.get_all(
            "Item Default",
            filters={"parenttype": "Item", "parent": ["in", [i.name for i in items] or [""]]},
            fields=["parent", "company", "default_warehouse", "default_supplier"],
        ):
            defaults.setdefault(row.parent, {})[row.company] = row
        owners_set = rows_added = rows_completed = right = 0
        notes = {}
        for item in items:
            new_owner, changes, item_notes = plan_item(
                item.name, item.get(OWNER_FIELD), defaults.get(item.name, {}), owner, shop, warehouses, suppliers
            )
            for note in item_notes:
                notes[note] = notes.get(note, 0) + 1
            if not new_owner and not changes:
                right += 1
                continue
            owners_set += bool(new_owner)
            for company in changes:
                if company in defaults.get(item.name, {}):
                    rows_completed += 1
                else:
                    rows_added += 1
            if apply:
                doc = frappe.get_doc("Item", item.name)
                if new_owner:
                    doc.set(OWNER_FIELD, new_owner)
                for company, values in changes.items():
                    row = next((r for r in doc.item_defaults if r.company == company), None)
                    if not row:
                        row = doc.append("item_defaults", {"company": company})
                    for field, value in values.items():
                        row.set(field, value)
                doc.flags.ignore_permissions = True
                # Saving a template makes ERPNext copy its fields onto every variant (Item Variant
                # Settings). The staging rehearsal of 20 Dec 2026 saw that change 370 variants (stock
                # item, country of origin, a disabled one enabled, suppliers dropped). Only the owner
                # and the defaults rows are written here, so no variant is updated.
                doc.flags.dont_update_variants = True
                doc.save()
        verb = "" if apply else "would be "
        say(f"Items read: {len(items)}; already right: {right}")
        say(f"Owning business {verb}set: {owners_set}; Item Defaults rows {verb}added: {rows_added}, {verb}completed: {rows_completed}")
        for note, count in sorted(notes.items()):
            say(f"LISTED: {note}, on {count} Items (left empty)")
        if apply:
            frappe.db.commit()
            say("Written.")
        else:
            frappe.db.rollback()
            say("Nothing was written.")
        return 2 if notes else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
