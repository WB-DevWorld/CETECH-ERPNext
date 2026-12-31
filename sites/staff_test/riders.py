"""Gives the Dispatch Board of a TEST site what it needs before it can send anything.

The board is one box, and with the box alone it stops everybody: ERPNext asks each run for a vehicle and
each courier's Shipment for the address where the parcels are fetched. Without them a storekeeper who has
just sent a parcel out reads "Our riders cannot be chosen yet" and "A courier cannot be chosen yet", and
there is no way on. So before switches.py ticks "Use the Dispatch Board and the Rider Page", this makes,
where missing:

- the Vehicle RIDER-MOTORBIKE, which all riders share;
- one Driver, "SAMPLE Rider", unless the site has an active one;
- the address of the company's shop, where couriers fetch, unless the settings name one already;
- on Bridge Dispatch Settings: Vehicle for Runs, Couriers Pick Up From, and one more line in Couriers,
  "Bus station", for the orders that leave by bus.

    ../env/bin/python riders.py <site> --company "CETECH Ghana" --street "..." --city "..." --phone "..."
    ... --apply

It ticks nothing, changes nothing that a person filled in, and a second run finds nothing to do. It refuses
a site that is not marked as a test site ("cetech_sample_products": 1 in its site_config.json). Never on
production. Run from the bench's `sites` folder, as plain Python. Exit codes: 0 done, 1 refused.
"""

import argparse
import sys

try:
	import frappe
except ImportError:  # the decisions below are tested without a bench
	frappe = None

MARK = "cetech_sample_products"
SETTINGS = "Bridge Dispatch Settings"
VEHICLE = "RIDER-MOTORBIKE"
RIDER = "SAMPLE Rider"
BUS = "Bus station"


# ---------------------------------------------------------------- decisions (no database)


def is_a_test_site(conf):
	"""Only a site that says so itself: a missing mark is a no."""
	return str((conf or {}).get(MARK) or "0") == "1"


def with_the_bus(couriers):
	"""The list of couriers, one on each line, with the bus station at its end when it is not on it."""
	lines = [line.strip() for line in (couriers or "").splitlines() if line.strip()]
	if BUS.lower() not in [line.lower() for line in lines]:
		lines.append(BUS)
	return "\n".join(lines)


# ---------------------------------------------------------------- the site


def say(text):
	print(text, flush=True)


def ensure_vehicle(apply):
	if frappe.db.exists("Vehicle", VEHICLE):
		say(f"there       Vehicle {VEHICLE}")
		return VEHICLE
	say(f"{'made' if apply else 'would make'}   Vehicle {VEHICLE}")
	unit = next((name for name in ("Litre", "Nos") if frappe.db.exists("UOM", name)), None)
	frappe.get_doc(
		{"doctype": "Vehicle", "license_plate": VEHICLE, "make": "Any", "model": "Motorbike", "last_odometer": 0, "uom": unit, "fuel_type": "Petrol"}
	).insert()
	return VEHICLE


def ensure_rider(phone, apply):
	if frappe.db.exists("Driver", {"status": "Active"}):
		say("there       a Driver who is active")
		return
	say(f"{'made' if apply else 'would make'}   Driver {RIDER}")
	frappe.get_doc({"doctype": "Driver", "full_name": RIDER, "status": "Active", "cell_number": phone}).insert()


def ensure_address(settings, company, street, city, phone, apply):
	if settings.pickup_address:
		say("there       the address where couriers fetch")
		return settings.pickup_address
	title = f"SAMPLE {company} shop"
	have = frappe.db.get_value("Address", {"address_title": title}, "name")
	if have:
		say(f"there       Address {have}")
		return have
	say(f"{'made' if apply else 'would make'}   Address {title}")
	country = frappe.db.get_value("Company", company, "country")
	address = frappe.get_doc(
		{
			"doctype": "Address",
			"address_title": title,
			"address_type": "Shipping",
			"address_line1": street,
			"city": city,
			"country": country,
			"phone": phone,
			"is_your_company_address": 1,
			"links": [{"link_doctype": "Company", "link_name": company}],
		}
	)
	address.insert()
	return address.name


def main():
	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	parser.add_argument("site")
	parser.add_argument("--company", required=True)
	parser.add_argument("--street", required=True)
	parser.add_argument("--city", required=True)
	parser.add_argument("--phone", required=True)
	parser.add_argument("--apply", action="store_true")
	args = parser.parse_args()
	frappe.init(site=args.site)
	frappe.connect()
	try:
		frappe.set_user("Administrator")
		if not is_a_test_site(frappe.conf):
			say(f'REFUSED: the site does not say that it is for tests ("{MARK}": 1 in its site_config.json).')
			return 1
		if not frappe.db.exists("Company", args.company):
			say(f"REFUSED: there is no company {args.company}.")
			return 1
		vehicle = ensure_vehicle(args.apply)
		ensure_rider(args.phone, args.apply)
		settings = frappe.get_single(SETTINGS)
		address = ensure_address(settings, args.company, args.street, args.city, args.phone, args.apply)
		wanted = {"vehicle": settings.vehicle or vehicle, "pickup_address": address, "couriers": with_the_bus(settings.couriers)}
		changed = [field for field, value in wanted.items() if (settings.get(field) or "") != value]
		for field in changed:
			say(f"{'set' if args.apply else 'would set'}   {SETTINGS} / {settings.meta.get_label(field)}")
		if changed:
			settings.update(wanted)
			settings.save()
		if args.apply:
			frappe.db.commit()
			say("The Dispatch Board can offer riders and couriers. Ticking its box is the next step (switches.py).")
		else:
			frappe.db.rollback()
			say("Dry run: nothing was written.")
		return 0
	except Exception:
		frappe.db.rollback()
		raise
	finally:
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main())
