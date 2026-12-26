"""Set the practice site up as production is: companies, tax, the till, people, goods and the store connection.

Run by start.sh, from the bench's `sites` folder, on a site made a moment before:

    ../env/bin/python prepare.py <site> --this-is-a-test-site

The companies, tax lines, till and receipts come from the same scripts that set up production, so a fault in
one of them shows here first. Everything typed below is made up. Refused: a site without `allow_tests`.
"""

import argparse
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
PEOPLE = {
    "editor": ["PIM Editor"],
    "reviewer": ["PIM Reviewer"],
    "manager": ["PIM Manager"],
    "sales": ["Sales User", "Sales Manager", "Accounts User", "Stock User", "Stock Manager"],
    "cashier": ["Journeys Cashier"],
    "owner_staff": ["Sales User", "Accounts User", "Stock User"],
}
# code: company, price with tax, cost, pieces, where the PIM shows it, where it is not sold
GOODS = {
    "J-DRILL": (SHOP, 120, 60, 80, ("medusa_cb", "medusa_cetech"), ()),
    "J-BULB": (SHOP, 25, 10, 80, ("medusa_cb", "medusa_cetech"), ()),
    "J-GLOVE": (SHOP, 12, 5, 80, ("medusa_cb",), ("medusa_cetech",)),
    "J-LAST": (SHOP, 90, 40, 3, ("medusa_cb",), ("medusa_cetech",)),
    "J-FAN": (SHOP, 240, 150, 40, ("medusa_cetech",), ("medusa_cb",)),
    "J-CEMENT": (OWNER, 60, 30, 40, ("medusa_cg",), ()),
}
# What a person at the till may do. As on production, a cashier may not read Sales Channel, Pricing Rule,
# Selling Settings, Tax Category or Item Tax Template, and the till has to work without them.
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
    "Address",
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
    from frappe.utils.password import update_password

    make("Role", role_name="Journeys Cashier", desk_access=1)
    make("Custom Role", page="point-of-sale", roles=[{"role": "Journeys Cashier"}, {"role": "Sales User"}])
    for doctype in (*CASHIER_MAY, *CASHIER_READS):
        add_permission(doctype, "Journeys Cashier", 0)
        for right in CASHIER_MAY.get(doctype, "").split():
            update_permission_property(doctype, "Journeys Cashier", 0, right, 1)
    for name, roles in PEOPLE.items():
        make(
            "User",
            email=login(name),
            first_name=name.title(),
            send_welcome_email=0,
            user_type="System User",
            roles=[{"role": role} for role in roles],
        )
        update_password(login(name), PASSWORD)
    make("User Permission", user=login("owner_staff"), allow="Company", for_value=OWNER, apply_to_all_doctypes=1)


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
    from cetech_pim.tests import factories as pim

    for number, (code, (company, price, cost, pieces, places, not_sold_on)) in enumerate(GOODS.items(), 1):
        warehouse, cost_center = WAREHOUSES[company]
        pim.make_item(
            code,
            item_name=code,
            owning_company=company,
            item_defaults=[{"company": company, "default_warehouse": warehouse, "selling_cost_center": cost_center}],
            barcodes=[{"barcode": f"J{number:011d}"}],
        )
        make("Item Price", item_code=code, price_list=PRICES, price_list_rate=price)
        line = {"item_code": code, "qty": pieces, "t_warehouse": warehouse, "basic_rate": cost}
        make("Stock Entry", stock_entry_type="Material Receipt", company=company, items=[line]).submit()
        frappe.db.commit()
        product(code, places, not_sold_on)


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


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site")
    parser.add_argument("--this-is-a-test-site", action="store_true", required=True)
    parser.add_argument("--keys", default="/tmp/journeys.json")
    args = parser.parse_args()
    frappe.init(site=args.site)
    frappe.connect()
    if not frappe.conf.allow_tests:
        sys.exit("Refused: this site does not have allow_tests, so it may be somebody's.")
    frappe.set_user("Administrator")
    frappe.flags.mute_emails = True
    with open(args.keys) as f:
        keys = json.load(f)
    first_company()
    companies()
    people()
    till()
    pim_words()
    store(keys)
    goods()
    frappe.db.commit()


if __name__ == "__main__":
    main()
