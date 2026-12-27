"""Where every order comes from: storefront, commerce platform and the platform's order number (Frank, 20 Dec 2026).

Frank: "is it clear which storefront and commerce platform each order is coming from? its vital that
you mark or tag them well", then "I think your suggestion is good ... use CETECH Woo ... there will be
several other woocommerce storefront connected later". Three tags, on every order and on every
document that follows from it, in the shop and in the businesses that supply it (ADR-0011):

1. **Storefront**: the Sales Channel tag (`sales_channels.py`): Shop till, Desk, CETECH web store,
   Matlao app, CETECH Woo, and one more for each WooCommerce storefront connected later.
2. **Commerce platform**: the field "Commerce platform" this script makes: ERPNext till, ERPNext desk,
   Medusa, WooCommerce. The store app (cetech_commerce_bridge) fills it: Medusa or WooCommerce on the
   orders it makes, ERPNext till on till sales, ERPNext desk on anything else typed in ERPNext. Staff
   can add a platform later under Customize Form; a second run keeps it.
3. **Store order number**: the field "Store order number": the platform's own number (Medusa's
   display number, WooCommerce's order number), searchable, the same on the Sales Order, its Delivery
   Note, Sales Invoice and Payment Entry, and on the businesses' matching documents.

ERPNext copies both fields from one document to the next when it makes one from another (same
field name), so a Delivery Note or Sales Invoice made from a store order keeps them.

It also adds to the Company form the box "Supplies the shop per online order" (off): when ticked
on a supplying business, the store app orders that business's goods of each online order from it
(a Purchase Order in the shop, the matching Sales Order in the business), so the business sees and
supplies the order in its own company. Off: the shop sells from its own shelf and the business sees
its online and till sales in the report "Shop sales of our goods". Needs the store app with that
copy (cetech_commerce_bridge after 0.15.3); without it the box does nothing.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/order_tags.py <site>            # dry run
        ../env/bin/python /path/to/order_tags.py <site> --apply

Dry run unless --apply; a second run changes nothing; it never removes a field or an option.
Exit codes: 0 finished; 1 refused or failed.
"""

import sys

PLATFORM = "commerce_platform"
ORDER_NUMBER = "store_order_number"
SUPPLIES = "supplies_online_orders"
PLATFORMS = ("ERPNext till", "ERPNext desk", "Medusa", "WooCommerce")

# The record types that carry the tags, and the field each goes after on the form.
DOCTYPES = {
    "Sales Order": "po_date",
    "Delivery Note": "po_date",
    "Sales Invoice": "po_date",
    "POS Invoice": "po_date",
    "Payment Entry": "party_name",
    "Purchase Order": "supplier_name",
    "Purchase Receipt": "supplier_name",
    "Purchase Invoice": "supplier_name",
}

# On what a buyer and a storekeeper fill in, the two show only where the goods are for an order of an
# online shop. On every other Purchase Order they were two empty boxes between the supplier and the
# goods, with nothing for the buyer to write in them (seen walking it as a buyer, 27 Dec 2026).
BUYING = ("Purchase Order", "Purchase Receipt", "Purchase Invoice")
FOR_A_STORE_ORDER = f"eval:doc.{ORDER_NUMBER} || (doc.{PLATFORM} && !doc.{PLATFORM}.startsWith('ERPNext'))"


def say(text):
    print(text, flush=True)


class Run:
    def __init__(self, apply):
        self.apply = apply
        self.changes = 0
        self.right = 0

    def change(self, text):
        self.changes += 1
        say(f"{text}: {'changed' if self.apply else 'would change'}")

    def ok(self, text):
        self.right += 1
        say(f"{text}: already right")


def options_text(have):
    """The Select options to keep: every option already there (staff may have added platforms), then
    each of PLATFORMS still missing, after a first empty one. None when nothing is missing."""
    lines = [line.strip() for line in (have or "").split("\n")]
    kept = [line for line in lines if line]
    missing = [name for name in PLATFORMS if name not in kept]
    if not missing and lines and lines[0] == "":
        return None
    return "\n" + "\n".join(kept + missing)


def shown(doctype):
    """When the form shows the two fields; empty means always."""
    return FOR_A_STORE_ORDER if doctype in BUYING else ""


def platform_field(after, depends_on=""):
    return {
        "depends_on": depends_on,
        "fieldname": PLATFORM,
        "label": "Commerce platform",
        "fieldtype": "Select",
        "options": "\n" + "\n".join(PLATFORMS),
        "insert_after": after,
        "in_standard_filter": 1,
        "description": "Where the order was taken: ERPNext till, ERPNext desk, Medusa or WooCommerce. Filled by the store app; the storefront is the Sales Channel.",
    }


def order_number_field(depends_on=""):
    return {
        "depends_on": depends_on,
        "fieldname": ORDER_NUMBER,
        "label": "Store order number",
        "fieldtype": "Data",
        "insert_after": PLATFORM,
        "in_standard_filter": 1,
        "search_index": 1,
        "description": "The platform's own order number (Medusa or WooCommerce), the same on every document of the order.",
    }


def supplies_field(after):
    return {
        "fieldname": SUPPLIES,
        "label": "Supplies the shop per online order",
        "fieldtype": "Check",
        "default": "0",
        "insert_after": after,
        "description": "TICK only if this business keeps the stock for its online sales and delivers them to the shop itself: for each online order with its goods, the shop sends it a Purchase Order and it gets a draft Sales Order here to deliver and invoice. LEAVE UNTICKED if the shop sells its goods from the shop's own shelf (goods the shop has already bought from it): no order is sent, and its sales show in the report Shop Sales of Our Goods. Either way, a sale is invoiced to the shop only once.",
    }


def ensure_field(frappe, run, doctype, wanted):
    from frappe.custom.doctype.custom_field.custom_field import create_custom_field

    name = frappe.db.get_value("Custom Field", {"dt": doctype, "fieldname": wanted["fieldname"]})
    label = f"{doctype}: {wanted['label']}"
    if not name:
        run.change(f"{label}: missing -> made")
        if run.apply:
            create_custom_field(doctype, wanted)
        return
    if wanted["fieldtype"] == "Select":
        new = options_text(frappe.db.get_value("Custom Field", name, "options"))
        if new is not None:
            run.change(f"{label}: options -> {', '.join(o for o in new.split(chr(10)) if o)}")
            if run.apply:
                frappe.db.set_value("Custom Field", name, "options", new)
                frappe.clear_cache(doctype=doctype)
            return
    have = frappe.db.get_value("Custom Field", name, ["description", "depends_on"], as_dict=True)
    put = {}
    if (have.description or "") != wanted["description"]:
        put["description"] = wanted["description"]
        run.change(f"{label}: help text under the field -> today's")
    # Only where this script asks for one: a rule that staff set on another form is left alone.
    if wanted.get("depends_on") and (have.depends_on or "") != wanted["depends_on"]:
        put["depends_on"] = wanted["depends_on"]
        run.change(f"{label}: shows only for an online shop's order")
    if put:
        if run.apply:
            frappe.db.set_value("Custom Field", name, put)
            frappe.clear_cache(doctype=doctype)
        return
    run.ok(label)


def run_all(frappe, run):
    for doctype, after in DOCTYPES.items():
        if not frappe.db.exists("DocType", doctype):
            say(f"{doctype}: not on this site; skipped")
            continue
        ensure_field(frappe, run, doctype, platform_field(after, shown(doctype)))
        ensure_field(frappe, run, doctype, order_number_field(shown(doctype)))
    after = "shop_commission_percent" if frappe.get_meta("Company").has_field("shop_commission_percent") else "abbr"
    ensure_field(frappe, run, "Company", supplies_field(after))


def parse(argv):
    args = [a for a in argv if not a.startswith("--")]
    flags = {a for a in argv if a.startswith("--")}
    unknown = flags - {"--apply"}
    if unknown or len(args) != 1:
        raise SystemExit(f"usage: order_tags.py <site> [--apply]{'; unknown ' + ', '.join(sorted(unknown)) if unknown else ''}")
    return args[0], "--apply" in flags


def main(argv):
    site, apply = parse(argv)
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    try:
        run = Run(apply)
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
        run_all(frappe, run)
        if apply:
            frappe.db.commit()
        else:
            frappe.db.rollback()
        say(f"{'Applied' if apply else 'Dry run'}: {run.changes} {'changed' if apply else 'to change'}, {run.right} already right.")
        if not apply:
            say("Nothing was written.")
        return 0
    except SystemExit:
        frappe.db.rollback()
        raise
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
