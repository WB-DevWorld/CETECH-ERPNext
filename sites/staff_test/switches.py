"""Switches a TEST site's features on from a private list, reads them back, and keeps the way back.

Everything the apps can do starts switched off. Before staff test a site, one list says what is on there.
This program takes that list (JSON, private: it names accounts, warehouses and shops) and writes nothing
until --apply:

    ../env/bin/python switches.py <site> --list on.json --shops staging.example.com            # dry run
    ../env/bin/python switches.py <site> --list on.json --shops ... --keep before.json --apply
    ../env/bin/python switches.py <site> --undo before.json --shops ... --apply                # the way back

The list is an array, done in order. "name" is left out for a settings page; "why" is printed:

    [{"doctype": "PIM Settings", "set": {"voice_notes": 1}, "why": "recordings, without AI"},
     {"doctype": "Bridge Store Connection", "name": "shop_staging", "set": {"send_stock": 1},
      "rows": {"stock_warehouses": [{"warehouse": "Stores - X"}]}}]

"rows" replaces a whole table. Records are saved as ERPNext saves them, so every check of the apps holds. A
line that is refused is named and left out, and the others go on (exit code 2): one missing account does
not keep the rest of the site switched off.

**It refuses the whole site** (exit code 1, nothing written) when the site could reach somebody real:

- the address of a shop, on a connection or an external instance that is on, whose host is not in --shops;
- e-mail that is not muted (mute_emails in the site's settings) while an account can send;
- a payment service's key that is not a test key.

Run from the bench's `sites` folder, after a backup. Never on production.
"""

import argparse
import json
import sys
from urllib.parse import urlsplit

try:
	import frappe
except ImportError:  # the decisions below are tested without a bench
	frappe = None


# ---------------------------------------------------------------- decisions (no database)


def host(address):
	"""The host name of an address, with or without https:// in front."""
	address = (address or "").strip().lower()
	return urlsplit(address if "//" in address else f"//{address}").hostname or ""


def reasons_to_refuse(shops, addresses, mail_can_leave, payment_keys):
	"""Why this site may not be switched on. `addresses` is [(where, address)]."""
	allowed = {host(shop) for shop in shops}
	found = [f"{where} leads to {host(address) or 'no address'}, which is not named in --shops" for where, address in addresses if host(address) not in allowed]
	if mail_can_leave:
		found.append("an e-mail account can send and mute_emails is not set")
	found += [f"{where} holds a payment key that is not a test key" for where, key in payment_keys if key and not key.startswith("sk_test_")]
	return found


def plain(value):
	"""A value as it is compared: 1, "1" and True are one; None and "" are one."""
	if value is None or value == "":
		return ""
	if isinstance(value, bool):
		value = int(value)
	if isinstance(value, float) and value == int(value):
		value = int(value)
	return str(value)


def differences(now, wanted):
	"""{field: (now, wanted)} for each field that is not as wanted."""
	return {field: (now.get(field), value) for field, value in wanted.items() if plain(now.get(field)) != plain(value)}


def same_rows(now, wanted):
	"""Whether a table already holds these rows, in this order, as far as the wanted ones say."""
	return len(now) == len(wanted) and all(not differences(row, want) for row, want in zip(now, wanted))


# ---------------------------------------------------------------- the site


def say(text):
	print(text, flush=True)


def look(shops):
	addresses, keys = [], []
	for name, address, on in frappe.get_all("PIM External Instance", fields=["name", "base_url", "enabled"], as_list=True):
		if on and address:
			addresses.append((f"External Instance {name}", address))
	for name in frappe.get_all("Bridge Store Connection", pluck="name"):
		doc = frappe.get_doc("Bridge Store Connection", name)
		if doc.store_address:
			addresses.append((f"Store Connection {name}", doc.store_address))
		keys.append((f"Store Connection {name}", doc.get_password("paystack_secret_key", raise_exception=False) or ""))
	mail = not frappe.conf.mute_emails and bool(frappe.db.count("Email Account", {"enable_outgoing": 1}))
	return reasons_to_refuse(shops, addresses, mail, keys)


def load(line):
	if frappe.get_meta(line["doctype"]).issingle:
		return frappe.get_doc(line["doctype"])
	return frappe.get_doc(line["doctype"], line["name"])


def one(line, apply):
	"""Do one line of the list. Returns what stood there before, in the shape of a line, or None if nothing changes."""
	doc = load(line)
	wanted, rows = line.get("set") or {}, line.get("rows") or {}
	unknown = [field for field in [*wanted, *rows] if not doc.meta.has_field(field)]
	if unknown:
		raise ValueError(f"this version has no box {', '.join(unknown)}")
	changed = differences({field: doc.get(field) for field in wanted}, wanted)
	tables = {field: want for field, want in rows.items() if not same_rows([row.as_dict() for row in doc.get(field) or []], want)}
	where = " ".join(filter(None, [line["doctype"], line.get("name")]))
	if not changed and not tables:
		say(f"as wanted   {where}")
		return None
	before = {"doctype": line["doctype"], "set": {field: now for field, (now, _) in changed.items()}, "rows": {}}
	if line.get("name"):
		before["name"] = line["name"]
	for field in tables:
		names = [f.fieldname for f in frappe.get_meta(doc.meta.get_field(field).options).fields if f.fieldtype not in ("Section Break", "Column Break", "Password")]
		before["rows"][field] = [{name: row.get(name) for name in names if row.get(name) not in (None, "")} for row in doc.get(field) or []]
	for field, (now, want) in changed.items():
		say(f"{'set' if apply else 'would set'}   {where} / {doc.meta.get_label(field)}: {plain(now) or 'empty'} -> {plain(want) or 'empty'}")
	for field, want in tables.items():
		say(f"{'set' if apply else 'would set'}   {where} / {doc.meta.get_label(field)}: {len(doc.get(field) or [])} rows -> {len(want)}")
	if line.get("why"):
		say(f"            {line['why']}")
	for field, want in wanted.items():
		doc.set(field, want)
	for field, want in tables.items():
		doc.set(field, want)
	# Saved in the dry run too, and taken back, so that a refusal of the app is seen before anything is written.
	doc.save()
	if apply:
		frappe.db.commit()
		again = load(line)
		left = differences({field: again.get(field) for field in wanted}, wanted)
		if left:
			say(f"NOT KEPT    {where}: {', '.join(left)}")
	return before


def main():
	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	parser.add_argument("site")
	what = parser.add_mutually_exclusive_group(required=True)
	what.add_argument("--list")
	what.add_argument("--undo")
	parser.add_argument("--shops", required=True, help="the hosts of the TEST shops this site may reach, with commas")
	parser.add_argument("--keep", help="where to write what stood there before; needed with --list --apply")
	parser.add_argument("--apply", action="store_true")
	args = parser.parse_args()
	if args.apply and args.list and not args.keep:
		parser.error("--apply needs --keep FILE, the way back")
	with open(args.list or args.undo) as f:
		lines = json.load(f)
	frappe.init(site=args.site)
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		refused = look(args.shops.split(","))
		if refused:
			say("REFUSED, nothing written:\n- " + "\n- ".join(refused))
			return 1
		before, failed = [], 0
		for line in lines:
			frappe.db.savepoint("line")
			try:
				old = one(line, args.apply)
			except Exception as exc:  # noqa: BLE001 - named, and the others go on
				frappe.db.rollback()
				frappe.clear_messages()
				failed += 1
				say(f"LEFT OUT    {line['doctype']} {line.get('name') or ''}: {type(exc).__name__}: {frappe.utils.strip_html(str(exc))[:300]}")
				continue
			if not args.apply:
				frappe.db.rollback(save_point="line")
			if old:
				before.insert(0, old)
				if args.apply and args.keep:
					with open(args.keep, "w") as f:
						json.dump(before, f, indent=1, default=str)
		say(f"{len(before)} {'changed' if args.apply else 'would change'}, {len(lines) - len(before) - failed} as wanted, {failed} left out")
		return 2 if failed else 0
	finally:
		frappe.db.rollback()
		frappe.destroy()


if __name__ == "__main__":
	sys.exit(main())
