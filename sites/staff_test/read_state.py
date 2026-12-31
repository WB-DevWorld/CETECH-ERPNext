"""What a test site holds, before its switches are set for staff: reads only.

    ../env/bin/python read_state.py <site> > state.txt        # from the bench's `sites` folder

It names accounts, warehouses, shops and logins, so its output is private: never in a repository or an
issue. No password, key or customer is printed; a key is said to be there or not.
"""

import sys
from collections import Counter

import frappe


def say(*parts):
	print(" | ".join("" if part is None else str(part) for part in parts), flush=True)


def part(title):
	print(f"\n## {title}", flush=True)


def rows(doctype, fields, limit=0, **filters):
	if not frappe.db.exists("DocType", doctype):
		say(f"{doctype}: not on this site")
		return
	meta = frappe.get_meta(doctype)
	have = [f for f in fields if f in ("name", "modified", "creation", "docstatus", "owner") or meta.has_field(f)]
	for row in frappe.get_all(doctype, fields=have, filters=filters, limit=limit, order_by="name"):
		say(*(f"{key}={value}" for key, value in row.items() if value not in (None, "", 0)))


def counts(doctype, field, **filters):
	if frappe.db.exists("DocType", doctype) and (field == "docstatus" or frappe.get_meta(doctype).has_field(field)):
		found = Counter(frappe.get_all(doctype, filters=filters, pluck=field))
		say(f"{doctype} by {field}", *(f"{key or 'empty'} {number}" for key, number in found.most_common(80)))


def record(doctype, name=None):
	"""Every filled box of a record, its tables too; a password only as filled or empty."""
	doc = frappe.get_doc(doctype, name) if name else frappe.get_doc(doctype)
	say(f"[{doctype} {name or ''}]")
	for field in doc.meta.fields:
		value = doc.get(field.fieldname)
		if field.fieldtype == "Password":
			say(f"  {field.fieldname}", "filled" if value else "EMPTY")
		elif field.fieldtype in ("Table", "Table MultiSelect"):
			names = [f.fieldname for f in frappe.get_meta(field.options).fields if f.fieldtype != "Password"]
			for row in value or []:
				say(f"  {field.fieldname} {row.idx}", *(f"{n}={row.get(n)}" for n in names if row.get(n) not in (None, "", 0)))
		elif value not in (None, "", 0):
			say(f"  {field.fieldname}", str(value)[:200])


def main():
	frappe.init(site=sys.argv[1])
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		part("Site")
		say(*(f"{app} {frappe.get_attr(app + '.__version__')}" for app in frappe.get_installed_apps()))
		say("mute_emails", frappe.conf.mute_emails, "scheduler paused", frappe.conf.pause_scheduler, "host_name", frappe.conf.host_name)
		rows("Email Account", ["name", "enable_outgoing", "enable_incoming"])
		rows("Webhook", ["name", "enabled", "webhook_doctype"])

		part("Settings pages")
		for name in ("PIM Settings", "PIM AI Settings", "ItemProduct Pricing Settings", "Bridge Dispatch Settings", "Bridge Picture Store", "Bridge Alerts", "AccessLobby Settings", "Delivery HQ Settings", "Selling Settings", "Buying Settings", "Stock Settings"):
			record(name)

		part("Shops")
		for doctype in ("PIM External Instance", "PIM Sales Surface", "Bridge Market", "Bridge Store Connection", "Bridge Delivery Set Up", "Bridge Company Settings"):
			if frappe.db.exists("DocType", doctype):
				for name in frappe.get_all(doctype, pluck="name", order_by="name"):
					record(doctype, name)
		for store in frappe.get_all("PIM External Instance", pluck="name"):
			say(store)
			counts("PIM External Entity Mapping", "internal_doctype", external_instance=store)
		for doctype, field in (("Bridge Outgoing Change", "status"), ("Bridge Outgoing Change", "held_for"), ("Bridge Store Order", "intake_state"), ("Bridge Store Product", "match_status")):
			counts(doctype, field)

		part("Products")
		counts("PIM Product Model", "editorial_state")
		counts("PIM Product Model", "lifecycle_status")
		counts("PIM Product Model", "product_family")
		rows("PIM Product Family", ["name", "family_name", "enabled", "ready_made_kind", "erp_item_group"])
		rows("PIM Category", ["name", "category_name", "is_group", "enabled"], limit=300)
		for detail in ("condition", "age_limit"):
			say(f"values of {detail}", frappe.db.count("PIM Product Attribute Value", {"attribute": detail}))
		counts("PIM WooCommerce Publication Profile", "external_instance")

		part("Companies, money, stock")
		rows("Company", ["name", "abbr", "default_currency", "country"])
		rows("Warehouse", ["name", "company", "warehouse_type", "is_rejected_warehouse"], is_group=0, disabled=0)
		rows("Price List", ["name", "currency", "selling", "buying"], enabled=1)
		for row in frappe.db.sql("select price_list, count(*) from `tabItem Price` group by price_list"):
			say("prices", *row)
		for row in frappe.db.sql("select warehouse, count(*), sum(actual_qty) from `tabBin` where actual_qty > 0 group by warehouse"):
			say("stock", *row)
		say("items", frappe.db.count("Item"), "enabled", frappe.db.count("Item", {"disabled": 0}))
		rows("Mode of Payment", ["name", "type", "enabled"])
		rows("Account", ["name", "account_type"], is_group=0, disabled=0, account_type=["in", ["Bank", "Cash", "Chargeable", "Round Off", "Receivable"]])
		rows("Fiscal Year", ["name", "year_start_date", "year_end_date"], disabled=0)
		rows("Pricing Rule", ["name", "title", "min_qty", "max_qty", "rate", "for_price_list", "customer_group"], limit=60, disable=0, selling=1)
		rows("POS Profile", ["name", "company", "warehouse", "disabled"])
		rows("POS Opening Entry", ["name", "user", "pos_profile", "status", "period_start_date"], status="Open")
		rows("Vehicle", ["name"])
		counts("Sales Order", "status")
		counts("Delivery Note", "status")

		part("People")
		for user in frappe.get_all("User", filters={"enabled": 1, "user_type": "System User"}, fields=["name", "role_profile_name", "last_login"], order_by="name"):
			roles = frappe.get_all("Has Role", filters={"parenttype": "User", "parent": user.name}, pluck="role")
			say(user.name, f"last {str(user.last_login or 'never')[:10]}", f"{len(roles)} roles", ", ".join(sorted(roles)[:40]))

		part("Errors of the last three days")
		since = frappe.utils.add_days(frappe.utils.now_datetime(), -3)
		for title, number in Counter(frappe.get_all("Error Log", filters={"creation": [">", since]}, pluck="method")).most_common(30):
			say(number, (title or "")[:140])
	finally:
		frappe.db.rollback()
		frappe.destroy()


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit(__doc__)
	main()
