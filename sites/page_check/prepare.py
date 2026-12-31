"""Make a TEST site ready for the page check: three logins and one product full of script.

Run from the bench's `sites` folder, never on a site anybody uses:

        PAGE_PASSWORD=... ../env/bin/python prepare.py <site> --this-is-a-test-site

Prints the product's code, which check.js opens. Refused: a site whose config does not have `allow_tests`.
"""

import argparse
import importlib.util
import json
import os
import sys

import frappe

KIND = "power_tools_cordless"
LOGINS = {"editor": "PIM Editor", "reviewer": "PIM Reviewer", "manager": "PIM Manager"}


def script(place):
    """What somebody could type into a box: if a page runs it, check.js reads the place in window.ranScript."""
    run = f"(window.ranScript=window.ranScript||[]).push('{place}')"
    return f'{place} <img src=x onerror="{run}"><script>{run}</script>"\'><svg onload="{run}">'


def logins(password):
    from frappe.utils.password import update_password

    for name, role in LOGINS.items():
        email = f"page.{name}@example.com"
        if not frappe.db.exists("User", email):
            user = frappe.get_doc(
                {
                    "doctype": "User",
                    "email": email,
                    "first_name": f"Page {name}",
                    "send_welcome_email": 0,
                    "user_type": "System User",
                    "roles": [{"role": role}],
                }
            )
            user.flags.no_welcome_mail = True
            user.insert(ignore_permissions=True)
        update_password(email, password)


def finish_set_up():
    """Without this every page of a new site leads to the set-up wizard."""
    frappe.db.set_single_value("System Settings", "setup_complete", 1)
    frappe.db.sql("update `tabInstalled Application` set is_setup_complete = 1")


def product():
    from cetech_pim.services import product_kinds, simple

    if not frappe.db.exists("PIM Product Family", KIND):
        product_kinds.add_kind(KIND)
    frappe.set_user("page.editor@example.com")
    # The PIM refuses a second product of the same name, so each run has its own.
    name = f"{frappe.generate_hash(length=6)} {script('name')}"[:140]
    code = simple.add_product(name, KIND)["name"]
    simple.save(
        code,
        json.dumps(
            {
                "text": {
                    "short_html": f"<p>{script('short')}</p>",
                    "long_html": f"<p>{script('long')}</p>",
                },
                "details": {
                    "cordless_platform": script("detail")[:140],
                    "in_the_box": script("box"),
                },
            }
        ),
    )
    # Frappe takes script out of what is saved. Put it back behind its back, as a careless import would, so
    # that the pages' own escaping is tried too.
    frappe.db.set_value("PIM Product Model", code, "product_name", name)
    for row in frappe.get_all(
        "PIM Product Attribute Value",
        {"parent": code, "value_text": ["!=", ""]},
        pluck="name",
    ):
        frappe.db.set_value(
            "PIM Product Attribute Value", row, "value_text", script("detail")[:140]
        )
    return code


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("site")
    parser.add_argument("--this-is-a-test-site", action="store_true")
    args = parser.parse_args()
    password = os.environ.get("PAGE_PASSWORD")
    if not args.this_is_a_test_site or not password:
        raise SystemExit(
            "REFUSED: give --this-is-a-test-site, and a password for the test logins in PAGE_PASSWORD."
        )
    frappe.init(args.site, sites_path=".")
    frappe.connect()
    frappe.set_user("Administrator")
    try:
        if not frappe.conf.get("allow_tests"):
            raise SystemExit(
                "REFUSED: this site's config does not have allow_tests, so it is not a test site."
            )
        if not importlib.util.find_spec("cetech_pim.services.use_counts"):
            raise SystemExit(
                "REFUSED: this PIM is older than 0.35.0, and check.js opens pages it does not have."
            )
        logins(password)
        finish_set_up()
        code = product()
        frappe.db.commit()
        frappe.clear_cache()
        print(code)
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main())
