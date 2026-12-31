"""Set the WooCommerce practice site up as production is: company, tax, people, the shop's connection and goods.

Run by start.sh, from the bench's `sites` folder, on a site made a moment before:

    ../env/bin/python prepare.py <site> --this-is-a-test-site

The company, its tax and the delivery account come from the same scripts that set up production, by way of
the Medusa journeys' own `prepare.py`, so a fault in one of them shows here first. The shop is a real
WooCommerce on this machine (start.sh). Everything typed below is made up. Refused: a site without `allow_tests`.
"""

import argparse
import importlib.util
import json
import subprocess
import sys

import frappe

_spec = importlib.util.spec_from_file_location("journeys_prepare", "/suite/sites/journeys/prepare.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

OWNER = base.OWNER  # CETECH Ghana: the company the WooCommerce shop sells for
PRICES = base.PRICES
STORE = "woo_practice"
SURFACE = "woo_shop"
SHOP_ADDRESS = "https://shop.woo.test"
WAREHOUSE, COST_CENTER = base.WAREHOUSES[OWNER]
CHANNEL = "CETECH Woo"
FAMILY, FAMILY_WITH_VERSIONS = "w_tool", "w_paint"
# code: price with tax, cost, pieces in stock
GOODS = {"W-HAMMER": (45, 20, 30), "W-TAPE": (12, 5, 6), "W-LAST": (80, 40, 1)}
# A product with versions: one Item for each colour.
PAINT = {"W-PAINT-RED": ("Red", 60, 30, 10), "W-PAINT-BLUE": ("Blue", 65, 30, 4)}


def login(name):
    return base.login(name)


def pim_words():
    """What the PIM needs before anybody can add a product: kinds, categories, the shop and its sales surface."""
    from cetech_pim.tests import factories as pim

    pim.ensure_language("en-GH")
    pim.make_group("woo", "Woo practice")
    pim.make_attribute("w_material", "Material", "woo", "Text")
    pim.make_attribute("w_colour", "Colour", "woo", "Text")
    pim.make_family(FAMILY, "Practice tool", [{"attribute": "w_material", "required": 1}])
    pim.make_family(
        FAMILY_WITH_VERSIONS,
        "Practice paint",
        [{"attribute": "w_material", "required": 1}, {"attribute": "w_colour", "variant_dimension": 1}],
    )
    top = pim.make_category("w_hardware", "Practice hardware", is_group=1)
    for code, name in (("w_tools", "Practice tools"), ("w_paints", "Practice paints")):
        category = pim.make_category(code, name)
        category.parent_pim_category = top.name
        category.save()
    if not frappe.db.exists("PIM External System", "woocommerce"):
        pim.make_system("woocommerce", "WooCommerce")
    pim.make_instance(STORE, "Practice WooCommerce shop", "woocommerce", base_url=SHOP_ADDRESS, outbound_mode="Live")
    if not frappe.db.exists("PIM Sales Surface", SURFACE):
        pim.make_surface(SURFACE, "Practice shop", STORE)


def market():
    """The Ghana market, by the store app's own go-live script, as a real site gets it (its dev/go_live)."""
    frappe.db.commit()
    script = "/home/frappe/frappe-bench/apps/cetech_commerce_bridge/dev/go_live/ghana_setup.py"
    names = ["--order-warehouse", "Stores", "--stock-warehouses", "Stores", "--store-price-list", PRICES]
    for more in (["--apply"], []):
        done = subprocess.run(
            [sys.executable, "-W", "ignore", script, frappe.local.site, *names, *more], capture_output=True, text=True
        )
        if done.returncode != 0:
            sys.exit(f"ghana_setup.py {' '.join(more)} ended with {done.returncode}:\n{(done.stdout + done.stderr)[-3000:]}")
        print("done: ghana_setup.py", *more, "|", done.stdout.strip().splitlines()[-2], flush=True)
        frappe.db.rollback()
        frappe.clear_cache()
        base.background_work()  # ERPNext adds the Sales Region box to its record types in the background


def store(keys):
    """The shop's connection, with a real key of the practice shop. Every switch starts off, as on a real site."""
    base.make(
        "Bridge Store Connection",
        external_instance=STORE,
        consumer_key=keys["key"],
        consumer_secret=keys["secret"],
        key_access="Read and Write",
        sales_channel=CHANNEL,
        drafts_from=f"{frappe.utils.nowdate()[:4]}-01-01",
    )
    frappe.db.commit()
    from cetech_commerce_bridge.woocommerce.connection import test_connection

    print("connection:", test_connection(STORE), flush=True)
    # The market is chosen after the first test, which reads the shop's main currency (go-live steps 4 and 5).
    connection = frappe.get_doc("Bridge Store Connection", STORE)
    connection.market = "Ghana"
    connection.save()
    frappe.db.commit()


def goods():
    for number, (code, (price, cost, pieces)) in enumerate(GOODS.items(), 1):
        stocked_item(number, code, price, cost, pieces)
    for number, (code, (_colour, price, cost, pieces)) in enumerate(PAINT.items(), 11):
        stocked_item(number, code, price, cost, pieces)


def stocked_item(number, code, price, cost, pieces):
    """An ERPNext Item of the shop's company with a price and stock. Its PIM product is made in the journeys."""
    base.item(code, OWNER, {"": price}, barcodes=[{"barcode": f"W{number:011d}"}])
    if pieces:
        line = {"item_code": code, "qty": pieces, "t_warehouse": WAREHOUSE, "basic_rate": cost}
        base.make("Stock Entry", stock_entry_type="Material Receipt", company=OWNER, items=[line]).submit()
    frappe.db.commit()
    print("item:", code, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site")
    parser.add_argument("--this-is-a-test-site", action="store_true", required=True)
    parser.add_argument("--keys", default="/tmp/woo-key.json")
    parser.add_argument("--only-shop", action="store_true", help="only the market, the shop's connection and the goods")
    args = parser.parse_args()
    frappe.init(site=args.site)
    frappe.connect()
    if not frappe.conf.allow_tests:
        sys.exit("Refused: this site does not have allow_tests, so it may be somebody's.")
    frappe.set_user("Administrator")
    frappe.flags.mute_emails = True
    with open(args.keys) as f:
        keys = json.load(f)
    if not args.only_shop:
        base.first_company()
        base.companies()
    if not frappe.db.exists("User", login("editor")):
        base.people()
        frappe.db.commit()
    base.logins()  # those added to the list since this site was made
    frappe.db.commit()
    if not frappe.db.exists("PIM External Instance", STORE):
        pim_words()
        frappe.db.commit()
    market()
    if not frappe.db.exists("Bridge Store Connection", STORE):
        store(keys)
    if not frappe.db.exists("Item", next(iter(GOODS))):
        goods()
    frappe.db.commit()


if __name__ == "__main__":
    main()
