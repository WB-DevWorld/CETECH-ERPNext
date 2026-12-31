"""Set the practice site up as production is: companies, tax, the till, people, goods, the store connection and buying.

Run by start.sh, from the bench's `sites` folder, on a site made a moment before:

    ../env/bin/python prepare.py <site> --this-is-a-test-site

The companies, tax lines, till and receipts come from the same scripts that set up production, so a fault in
one of them shows here first. Everything typed below is made up. Refused: a site without `allow_tests`.
"""

import argparse
import csv
import json
import subprocess
import sys

import frappe
import requests

SUITE = "/suite/erpnext"
SHOP, OWNER, PLANS = "Consolidated Businesses", "CETECH Ghana", "BPA CETECH GLOBAL LTD"
PRICES = "Standard Selling (incl. VAT)"
STORE = "medusa_journeys"
WAREHOUSES = {SHOP: ("Stores - CB", "Main - CB"), OWNER: ("Stores - CETECH", "Main - CETECH")}
PASSWORD = "journeys-0001"
# A role of the CETECH sites' own, which their stock and buying staff hold: it changes Items, Item Groups
# and Addresses and submits the three buying documents. Made here so that a walk is made as real staff.
OWN_BUYER = "Purchase User CETECH"
OWN_BUYER_MAY = {
    "Item": "write create",
    "Item Group": "write create",
    "Address": "write create",
    "Material Request": "write create submit",
    "Purchase Order": "write create submit",
    "Purchase Receipt": "write create submit",
}
PEOPLE = {
    "editor": ["PIM Editor"],
    "reviewer": ["PIM Reviewer"],
    "manager": ["PIM Manager"],
    "sales": ["Sales User", "Sales Manager", "Accounts User", "Stock User", "Stock Manager"],
    # "sales" may also book money and move goods, as one person does in a small shop. That hid a fault for weeks:
    # a draft payment was refused for whoever sells and has no accounts role. This one only sells.
    "salesperson": ["Sales User", "Sales Manager"],
    "cashier": ["Journeys Cashier"],
    "owner_staff": ["Sales User", "Accounts User", "Stock User"],
    # Buying, by the roles ERPNext itself asks for. A buyer may write a Request for Quotation, and only a
    # Purchase Manager may send it. Only a Quality Manager may record an inspection, only an Accounts User a
    # supplier's bill, and only a Stock Manager a Landed Cost Voucher.
    "buyer": ["Purchase User"],
    "buying_manager": ["Purchase User", "Purchase Manager"],
    "storekeeper": ["Stock User", "Quality Manager"],
    "accounts": ["Accounts User", "Stock Manager"],
    # A courier's Shipment: ERPNext lets only a Stock Manager make one and say how it ended.
    "stores_head": ["Stock User", "Stock Manager"],
    # What real stock staff hold on the CETECH sites (read there on 26 Dec 2026, counts only): one person is
    # storekeeper, buyer and approver of buying, with a role of the sites' own beside the standard ones, and
    # no selling or accounts role. The second is limited to the company that owns the goods, as several are.
    "stock_and_buying": ["Stock User", "Stock Manager", "Purchase Manager", OWN_BUYER],
    "stock_of_owner": ["Stock User", "Stock Manager", "Purchase Manager", OWN_BUYER],
    # The product cycle. ERPNext lets only a Sales Master Manager set a selling price, and the store app
    # only a System Manager tick a switch on a shop's connection.
    "prices": ["Sales Master Manager"],
    "system": ["System Manager"],
}
# code: company, price with tax, cost, pieces, where the PIM shows it, where it is not sold
GOODS = {
    "J-DRILL": (SHOP, 120, 60, 80, ("medusa_cb", "medusa_cetech"), ()),
    "J-BULB": (SHOP, 25, 10, 80, ("medusa_cb", "medusa_cetech"), ()),
    "J-GLOVE": (SHOP, 12, 5, 80, ("medusa_cb",), ("medusa_cetech",)),
    "J-LAST": (SHOP, 90, 40, 3, ("medusa_cb",), ("medusa_cetech",)),
    "J-FAN": (SHOP, 240, 150, 40, ("medusa_cetech",), ("medusa_cb",)),
    "J-CEMENT": (OWNER, 60, 30, 40, ("medusa_cg",), ()),
    # CETECH Ghana's own, approved for the other company's web shop as well and kept off it: the journey of two
    # companies selling one product lets it in there.
    "J-TORCH": (OWNER, 50, 20, 40, ("medusa_cg", "medusa_cetech"), ("medusa_cetech",)),
}
# Buying. Goods wait in the first warehouse until they are checked; what arrived broken is put in the second.
RECEIVING, DAMAGED = "Goods Received, To Check - CB", "Damaged on Arrival - CB"
SUPPLIERS = ("Journeys Supplier One", "Journeys Supplier Two")
MARKET = "Market purchase (cash)"
CHECKED = "Journeys checked on arrival"  # an item group whose goods are inspected when they arrive
KETTLE = (SHOP, 150, 50, 0, ("medusa_cb",), ("medusa_cetech",))  # as a line of GOODS: at one shop, none in stock
# Goods that are bought in the journeys and are in no shop. code: its prices with tax by unit, then what the Item needs.
BOUGHT = {
    "J-SOAP": ({"": 6}, {}),
    "J-TAPE": ({"": 9}, {}),
    "J-BRUSH": (
        {"Piece": 8, "Pack": 45},
        {
            "stock_uom": "Piece",
            "purchase_uom": "Carton",
            "uoms": [{"uom": "Pack", "conversion_factor": 6}, {"uom": "Carton", "conversion_factor": 72}],
            "barcodes": [{"barcode": "J00000000021", "uom": "Piece"}, {"barcode": "J00000000022", "uom": "Pack"}],
        },
    ),
    "J-RICE": ({}, {}),
}
REORDER = ("J-TAPE", "Stores - CB", 10, 24)  # asked for again at 10 or under, 24 at a time
# The shops' door for what customers asked for. Each shop's team has a login of its own with one role, which
# may send requests and read nothing. The third login has no role at all: somebody who found a key. The
# fourth is the team of the web shop, which stands in the same Medusa store as the first.
DOOR_ROLE = "Customer Request Sender"
DOOR = {"shop_matlao": [DOOR_ROLE], "shop_second": [DOOR_ROLE], "shop_without_role": [], "shop_web": [DOOR_ROLE]}
SECOND_STORE = "second_journeys"  # a second shop, which only sends requests: nothing is sent to it
# What a person at the till may do. As on production, a cashier may not read Sales Channel, Pricing Rule,
# Selling Settings, Tax Category, Item Tax Template or Address, and the till has to work without them. (Address
# stood among the rights below until 31 Dec 2026, and hid that a customer with an address stopped the till.)
CASHIER_MAY = {
    "POS Opening Entry": "write create submit",
    "POS Closing Entry": "write create submit",
    "Sales Invoice": "write create submit",
    "Customer": "create",
}
CASHIER_READS = (
    "POS Profile",
    "Item",
    "Item Price",
    "Bin",
    "Mode of Payment",
    "Price List",
    "Company",
    "Warehouse",
    "Currency",
    "Item Group",
    "Account",
    "Cost Center",
    "Contact",
    "POS Settings",
    "Stock Settings",
    "Accounts Settings",
    "Customer Group",
    "Territory",
    "Sales Taxes and Charges Template",
    "UOM",
    "Print Format",
    "Letter Head",
    "Fiscal Year",
)


def login(name):
    return f"{name}@journeys.test"


def suite(script, *args, allowed=(0,)):
    """One of the repository's own set-up scripts, in a process of its own as on a server."""
    frappe.db.commit()
    command = [sys.executable, "-W", "ignore", f"{SUITE}/{script}", frappe.local.site, *args]
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode not in allowed:
        sys.exit(f"{script} {' '.join(args)} ended with {done.returncode}:\n{(done.stdout + done.stderr)[-3000:]}")
    print("done:", script, *args, flush=True)
    frappe.db.rollback()
    frappe.clear_cache()


def background_work():
    """ERPNext puts the Sales Channel on its documents in the background, and nobody else works here."""
    frappe.db.commit()
    command = ["bench", "worker", "--burst", "--queue", "long,default,short"]
    subprocess.run(command, cwd="..", check=True, capture_output=True)
    frappe.db.rollback()
    frappe.clear_cache()


def first_company():
    from frappe.desk.page.setup_wizard.setup_wizard import setup_complete

    setup_complete(
        {
            "language": "English",
            "country": "Ghana",
            "timezone": "Africa/Accra",
            "currency": "GHS",
            "full_name": "Journeys",
            "email": login("wizard"),
            "password": PASSWORD,
            "company_name": OWNER,
            "company_abbr": "CETECH",
            "chart_of_accounts": "Standard",
            "fy_start_date": f"{frappe.utils.nowdate()[:4]}-01-01",
            "fy_end_date": f"{frappe.utils.nowdate()[:4]}-12-31",
            "setup_demo": 0,
        }
    )
    suite("pim/laptop_fixture.py")
    for name in ("Paystack Clearing", "Card Settlement Clearing"):
        make("Account", account_name=name, parent_account="Bank Accounts - CETECH", company=OWNER, account_type="Bank")
    make(
        "Company",
        company_name=SHOP,
        abbr="CB",
        default_currency="GHS",
        country="Ghana",
        create_chart_of_accounts_based_on="Existing Company",
        existing_company=OWNER,
    )
    if not frappe.db.exists("Price List", PRICES):
        make("Price List", price_list_name=PRICES, selling=1, enabled=1, currency="GHS")
    # Steps B4 and B5 of pim/setup_settings.py. Without a group ERPNext charges tax on top at the till.
    frappe.db.set_value("Customer", "Walk in", "customer_group", "Individual")
    frappe.db.set_single_value("Selling Settings", {"customer_group": "Individual", "territory": "Ghana"})


def make(doctype, **values):
    return frappe.get_doc({"doctype": doctype, **values}).insert()


def companies():
    suite("bridge/sales_channels.py", "--apply")
    suite("bridge/order_tags.py", "--apply")
    background_work()
    suite("companies/copy_accounts.py", "--to", SHOP, "--apply")
    suite("companies/fiscal_year.py", "--apply")
    for company in (OWNER, SHOP):
        suite("tax/company_tax.py", "--company", company, "--apply")
    suite("companies/plan_seller.py", "--apply")
    suite("tax/company_tax.py", "--company", PLANS, "--apply")
    suite("tax/company_tax.py", "--company", PLANS, "--vat", "off", "--apply")
    suite("receipts/receipt_templates.py", "--apply")
    suite("companies/delivery_income.py", "--apply")
    suite("companies/fulfilment_setup.py", "--apply")
    suite("companies/shop_till.py", "--apply")


def people():
    from frappe.permissions import add_permission, update_permission_property

    make("Role", role_name="Journeys Cashier", desk_access=1)
    make("Custom Role", page="point-of-sale", roles=[{"role": "Journeys Cashier"}, {"role": "Sales User"}])
    for doctype in (*CASHIER_MAY, *CASHIER_READS):
        add_permission(doctype, "Journeys Cashier", 0)
        for right in CASHIER_MAY.get(doctype, "").split():
            update_permission_property(doctype, "Journeys Cashier", 0, right, 1)
    own_roles()
    logins()
    make("User Permission", user=login("owner_staff"), allow="Company", for_value=OWNER, apply_to_all_doctypes=1)
    one_company("stock_of_owner", OWNER)
    # The owner's yes of 26 Dec 2026: stock staff read an address, so that the storekeeper, who holds
    # Stock User and no selling role, can make the Delivery Note of an order (erpnext/staff/README.md).
    suite("staff/read_addresses.py", "--apply")


def own_roles():
    """The sites' own role of stock and buying staff, with what it may do there. A second run changes nothing."""
    from frappe.permissions import add_permission, update_permission_property

    if frappe.db.exists("Role", OWN_BUYER):
        return
    make("Role", role_name=OWN_BUYER, desk_access=1)
    for doctype, rights in OWN_BUYER_MAY.items():
        add_permission(doctype, OWN_BUYER, 0)
        for right in rights.split():
            update_permission_property(doctype, OWN_BUYER, 0, right, 1)


def one_company(name, company):
    """This login works for one company: ERPNext then shows it that company's documents only."""
    wanted = {"user": login(name), "allow": "Company", "for_value": company}
    if not frappe.db.exists("User Permission", wanted):
        make("User Permission", apply_to_all_doctypes=1, **wanted)


def logins(people=PEOPLE, user_type="System User"):
    """A login for each of PEOPLE that has none yet."""
    from frappe.utils.password import update_password

    for name, roles in people.items():
        if frappe.db.exists("User", login(name)):
            continue
        make(
            "User",
            email=login(name),
            first_name=name.title(),
            send_welcome_email=0,
            user_type=user_type,
            roles=[{"role": role} for role in roles],
        )
        update_password(login(name), PASSWORD)


def till():
    name = frappe.db.get_value("POS Profile", {"company": SHOP})
    profile = frappe.get_doc("POS Profile", name)
    profile.append("applicable_for_users", {"user": login("cashier")})
    account = frappe.db.get_value("Account", {"company": SHOP, "account_name": ("like", "%Mobile Money%"), "is_group": 0})
    way = frappe.get_doc("Mode of Payment", "Mobile Money")
    if not any(row.company == SHOP for row in way.accounts):
        way.append("accounts", {"company": SHOP, "default_account": account})
        way.save()
    if not any(row.mode_of_payment == "Mobile Money" for row in profile.payments):
        profile.append("payments", {"mode_of_payment": "Mobile Money"})
    profile.save()


def pim_words():
    """What the PIM needs before anybody can add a product: a kind, a category and the places it is sold."""
    from cetech_pim.tests import factories as pim

    pim.ensure_language("en-GH")
    pim.make_group("journeys", "Journeys")
    pim.make_attribute("j_material", "Material", "journeys", "Text")
    pim.make_family("j_tool", "Journeys tool", [{"attribute": "j_material", "required": 1}])
    pim.make_category("j_tools", "Journeys tools")
    if not frappe.db.exists("PIM External System", "medusa"):
        pim.make_system("medusa", "Medusa")
    pim.make_instance(STORE, "Medusa of the journeys", "medusa", base_url="http://localhost:9000", outbound_mode="Live")
    for code, name in (("medusa_cb", "Matlao shop"), ("medusa_cetech", "CETECH web shop"), ("medusa_cg", "CETECH Ghana goods")):
        if not frappe.db.exists("PIM Sales Surface", code):
            pim.make_surface(code, name, STORE)


def store(keys):
    answer = requests.get("http://localhost:9000/admin/sales-channels", auth=(keys["bridge"], ""), timeout=30)
    channels = {row["name"]: row["id"] for row in answer.json()["sales_channels"]}
    make(
        "Bridge Store Connection",
        external_instance=STORE,
        medusa_secret_key=keys["bridge"],
        webhook_secret="test-only-bridge-webhook-secret-0000000001",
        key_access="Read and Write",
        sending_allowed=1,
        order_price_list=PRICES,
        store_price_list=PRICES,
        sales_channel="Matlao app",
        drafts_from=f"{frappe.utils.nowdate()[:4]}-01-01",
        delivery_account="Delivery Income - CB",
        **dict.fromkeys(
            ("send_products", "publish_new_products", "send_stock", "send_tax_lines", "tell_store_completed", "tell_store_shipped"), 1
        ),
        medusa_channels=[
            {"medusa_sales_channel": channels["Matlao shop"], "sales_channel": "Matlao app", "sales_surface": "medusa_cb"},
            {"medusa_sales_channel": channels["CETECH Next.js shop"], "sales_channel": "CETECH web store", "sales_surface": "medusa_cetech"},
            {"medusa_sales_channel": channels["Matlao plans"], "sales_channel": "Matlao plans"},
        ],
        medusa_surfaces=[
            {"sales_surface": "medusa_cb", "company": SHOP},
            {"sales_surface": "medusa_cetech", "company": SHOP},
            {"sales_surface": "medusa_cg", "company": OWNER},
        ],
    )
    frappe.db.commit()
    from cetech_commerce_bridge.medusa.connection import test_connection

    print("connection:", test_connection(STORE))
    paystack_for = ",".join((SHOP, PLANS, OWNER))
    suite("companies/shop_payments.py", "--held-by", "CJ CETECH", "--connection", STORE, "--paystack-for", paystack_for, "--apply")
    connection = frappe.get_doc("Bridge Store Connection", STORE)
    connection.update({"make_payment_entries": 1, "read_orders_hourly": 1, "read_orders_every_five_minutes": 1})
    connection.save()


def goods():
    for number, (code, line) in enumerate(GOODS.items(), 1):
        stocked_product(number, code, *line)


def stocked_product(number, code, company, price, cost, pieces, places, not_sold_on, **more):
    """An ERPNext Item with a price and stock, and its product in the PIM."""
    item(code, company, {"": price}, barcodes=[{"barcode": f"J{number:011d}"}], **more)
    if pieces:
        line = {"item_code": code, "qty": pieces, "t_warehouse": WAREHOUSES[company][0], "basic_rate": cost}
        make("Stock Entry", stock_entry_type="Material Receipt", company=company, items=[line]).submit()
    frappe.db.commit()
    product(code, places, not_sold_on)


def item(code, company, prices, **more):
    """An ERPNext Item of one company. prices: what one of each unit costs the customer; "" is the Item's own unit."""
    from cetech_pim.tests import factories as pim

    warehouse, cost_center = WAREHOUSES[company]
    defaults = {"company": company, "default_warehouse": warehouse, "selling_cost_center": cost_center}
    pim.make_item(code, item_name=code, owning_company=company, item_defaults=[defaults], **more)
    for unit, price in prices.items():
        make("Item Price", item_code=code, price_list=PRICES, price_list_rate=price, **({"uom": unit} if unit else {}))


def product(code, places, not_sold_on):
    """One product, by the hands it goes through: an editor, a reviewer and a manager."""
    from cetech_pim.services import simple
    from cetech_pim.tests import factories as pim

    frappe.set_user(login("editor"))
    name = simple.add_product(f"Journeys {code[2:].lower()}", "j_tool")["name"]
    simple.save(
        name,
        {
            "product": {"primary_category": "j_tools", "no_manufacturer_model": 1},
            "text": {"short_description": f"{code} for the journeys.", "long_description": "Line one.\nLine two."},
            "details": {"j_material": "Steel"},
        },
    )
    frappe.set_user("Administrator")
    picture = pim.make_media_asset(code.lower().replace("-", "_"), code, source_type="External URL", external_url=f"https://example.com/{code}.jpg")
    pim.make_product_media(name, picture.name, "primary_image")
    frappe.set_user(login("editor"))
    failed = simple.add_versions(name, [{"values": {}, "erp_item": code, "label": ""}], "1 piece")["failed"]
    for place in places:
        simple.set_place(name, place, 1)
    problems = [failed, simple.product(name)["left"], simple.send_for_check(name)["problems"]]
    frappe.set_user(login("reviewer"))
    problems.append(simple.pass_product(name)["problems"])
    frappe.set_user(login("manager"))
    problems.append(simple.pass_product(name)["problems"])
    problems.append(simple.make_ready_for_shops(name)["problems"])
    frappe.set_user("Administrator")
    # A Medusa shop sells every product of the companies it sells for, except those marked for it here.
    model = frappe.get_doc("PIM Product Model", name)
    for surface in not_sold_on:
        model.append("not_sold_on", {"sales_surface": surface, "reason": "For the journeys"})
    model.save()
    if any(problems):
        sys.exit(f"{code} did not get through the PIM: {problems}")
    frappe.db.commit()
    print("product:", code, flush=True)


def buying():
    """What the buying journeys need: the suite's own buying set-up, the logins, two suppliers and goods to buy.

    It makes only what is missing, so a practice system built before 26 December 2026 gets it with `--only-buying`.
    """
    logins()
    suite("buying/buying_setup.py", "--companies", f"{SHOP},{OWNER}", "--apply")
    for name in SUPPLIERS:
        if not frappe.db.exists("Supplier", name):
            make("Supplier", supplier_name=name, supplier_group="Local", supplier_type="Company")
    if not frappe.db.exists("Item Group", CHECKED):
        make("Item Group", item_group_name=CHECKED, parent_item_group="All Item Groups")
    if not frappe.db.exists("Item", "J-KETTLE"):
        stocked_product(len(GOODS) + 1, "J-KETTLE", *KETTLE, item_group=CHECKED)
    for code, (prices, more) in BOUGHT.items():
        if not frappe.db.exists("Item", code):
            item(code, SHOP, prices, item_group="Products", **more)  # named, or it lands in the inspected group
    frappe.db.commit()
    levels = "/tmp/journeys_reorder_levels.csv"
    with open(levels, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([("item_code", "warehouse", "reorder_level", "reorder_qty"), REORDER])
    asked = ("--only", "levels,inspect", "--reorder-levels", levels, "--inspect-item-groups", CHECKED)
    suite("buying/buying_setup.py", "--companies", SHOP, *asked, "--apply")
    # The shop's rule for prices from the landed cost (PIM D71). No price changes: nothing follows the cost yet,
    # and the goods of the other journeys have no cost on record. It ends with 2 for that reason.
    suite("companies/cost_prices.py", "--company", SHOP, "--out", "/tmp/journeys_cost_prices.csv", "--apply", allowed=(0, 2))


def product_cycle():
    """What the journeys of one product's whole cycle need beside buying: the logins of whoever sets prices and of
    a System Manager, the logins of two shops' teams for the door customers' requests come in by, and a second
    shop for the second of them. Its connection has nothing ticked but that door, so nothing is ever sent to it.

    It makes only what is missing, so a practice system built before these journeys gets it with
    `--only-product-cycle`.
    """
    from cetech_pim.tests import factories as pim

    own_roles()
    logins()
    one_company("stock_of_owner", OWNER)
    logins(DOOR, user_type="Website User")
    company_addresses()
    if not frappe.db.exists("PIM External Instance", SECOND_STORE):
        system = pim.make_system("journeys_shop", "Journeys second shop")
        pim.make_instance(SECOND_STORE, "Second shop of the journeys", system.name, base_url="https://second-shop.example.test")
    if not frappe.db.exists("Bridge Store Connection", SECOND_STORE):
        make(
            "Bridge Store Connection",
            external_instance=SECOND_STORE,
            order_company=SHOP,
            order_warehouse=WAREHOUSES[SHOP][0],
            receive_customer_requests=1,
            customer_requests_from=login("shop_second"),
        )
    frappe.db.commit()
    # Goods that one company owns and the other sells pass between them with a Sales Invoice and the Purchase
    # Invoice made from it (ADR-0011): each company as the other's internal customer or supplier, the taxes for
    # that, and what the owner charges the shop company. All three leave alone what is already right.
    suite("companies/business_companies.py", "--businesses", "none", "--also", OWNER, "--apply")
    for company in (OWNER, SHOP):
        suite("tax/company_tax.py", "--company", company, "--apply")
    suite("companies/transfer_prices.py", "--apply", allowed=(0, 2))


def company_addresses():
    """A made-up address for each company that has none. ERPNext refuses a courier's Shipment for a company
    without an address, which staging's first delivery trial met and the practice system could not."""
    for company in (OWNER, SHOP):
        linked = {"link_doctype": "Company", "link_name": company, "parenttype": "Address"}
        if frappe.get_all("Dynamic Link", filters=linked, limit=1):
            continue
        make(
            "Address",
            address_title=company,
            address_type="Office",
            address_line1="1 Practice Street",
            city="Accra",
            country="Ghana",
            is_your_company_address=1,
            links=[{"link_doctype": "Company", "link_name": company}],
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site")
    parser.add_argument("--this-is-a-test-site", action="store_true", required=True)
    parser.add_argument("--keys", default="/tmp/journeys.json")
    parser.add_argument("--only-buying", action="store_true", help="add the buying set-up to a system that is already built")
    parser.add_argument("--only-product-cycle", action="store_true", help="add what the product cycle's journeys need to such a system")
    args = parser.parse_args()
    frappe.init(site=args.site)
    frappe.connect()
    if not frappe.conf.allow_tests:
        sys.exit("Refused: this site does not have allow_tests, so it may be somebody's.")
    frappe.set_user("Administrator")
    frappe.flags.mute_emails = True
    if args.only_buying or args.only_product_cycle:
        buying() if args.only_buying else product_cycle()
        frappe.db.commit()
        return
    with open(args.keys) as f:
        keys = json.load(f)
    first_company()
    companies()
    people()
    till()
    pim_words()
    store(keys)
    goods()
    buying()
    product_cycle()
    frappe.db.commit()


if __name__ == "__main__":
    main()
