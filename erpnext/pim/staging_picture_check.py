"""Checks on STAGING that pictures reach Medusa as the PIM says (Bridge 0.22.0, PIM 0.29.0).

Makes one practice product of its own (PICCHECK), in two colours with three pictures, and touches no
other product. Refuses any store that is not marked Staging. Shows no key.

From the bench's `sites` folder, as plain Python:
    ../env/bin/python staging_picture_check.py <site> <store connection> <sales surface> --look
    ../env/bin/python staging_picture_check.py <site> <store connection> <sales surface> --run <approver's login>

--look only reads. --run makes the product (or takes up the one of an earlier run), sends it, changes it, sends again, and at the end takes
it out of every sales channel. Each line says PASS or FAIL.
"""

import json
import sys

ITEMS = {"red": "PICCHECK-RED", "blue": "PICCHECK-BLUE"}
NAME = "Picture check (practice, not for sale)"


class Check:
	def __init__(self, frappe, store, surface, approver, commit=True):
		self.f, self.store, self.surface, self.approver, self.commit = frappe, store, surface, approver, commit
		self.failed = 0

	def say(self, ok, text, detail=""):
		self.failed += not ok
		print(("PASS " if ok else "FAIL ") + text + (f"  [{detail}]" if detail and not ok else ""), flush=True)

	def keep(self):
		if self.commit:
			self.f.db.commit()

	def look(self):
		f = self.f
		instance = f.db.get_value("PIM External Instance", self.store, ["environment", "outbound_mode", "enabled"], as_dict=True)
		if not instance or instance.environment != "Staging":
			raise SystemExit(f"REFUSED: {self.store} is not marked Staging: {instance}. Nothing done")
		print("store:", dict(instance))
		print("connection:", dict(f.db.get_value("Bridge Store Connection", self.store, ["send_products", "store_price_list", "publish_new_products"], as_dict=True)))
		from cetech_commerce_bridge.medusa.products import channel_gates

		print("channels and surfaces:", channel_gates(self.store))
		print("surfaces of the store:", f.get_all("Bridge Medusa Surface", filters={"parent": self.store}, fields=["sales_surface", "company"]) if f.db.exists("DocType", "Bridge Medusa Surface") else "?")
		from cetech_commerce_bridge.picture_store.copies import is_on

		print("Picture Store on:", bool(is_on()), "| copies:", f.db.count("Bridge Picture Copy"))
		print("apps:", {app: f.get_attr(f"{app}.__version__") for app in ("cetech_pim", "cetech_commerce_bridge")})
		print("pictures to borrow:", self.addresses())
		print("practice product there already:", f.db.get_value("PIM SKU", {"erp_item": ITEMS["red"]}, "product_model"))

	def addresses(self):
		rows = self.f.get_all(
			"PIM Media Asset",
			filters={"asset_kind": "Image", "enabled": 1, "external_url": ["like", "https://%"], "asset_code": ["not like", "piccheck%"]},
			pluck="external_url", order_by="creation",
		)
		return list(dict.fromkeys(url.strip() for url in rows))[:3]

	def new(self, doctype, **values):
		return self.f.get_doc({"doctype": doctype, **values}).insert()

	def make(self, price_list, urls):
		from cetech_pim.services import bulk_items, simple, version_pictures
		from cetech_pim.services.locales import primary_locale

		f = self.f
		pattern = f.get_doc("Item", f.get_all("PIM SKU", filters={"enabled": 1, "erp_item": ["is", "set"]}, pluck="erp_item", order_by="creation desc")[0])
		for code in ITEMS.values():
			item = f.copy_doc(pattern)
			item.update({"item_code": code, "item_name": f"{NAME} {code}", "image": None, "disabled": 0, "description": NAME})
			item.set("barcodes", [])
			item.insert()
			self.new("Item Price", item_code=code, price_list=price_list, price_list_rate=5, uom=item.stock_uom)
		self.new("PIM Attribute Group", group_code="piccheck", group_name="Picture check", enabled=1)
		colour = self.new("PIM Attribute", attribute_code="piccheck_colour", attribute_name="Colour", attribute_group="piccheck", data_type="Select", enabled=1)
		options = {c: self.new("PIM Attribute Option", attribute=colour.name, option_code=c, option_label=c.title(), enabled=1).name for c in ITEMS}
		family = self.new("PIM Product Family", family_code="piccheck", family_name="Picture check", enabled=1, family_attributes=[{"attribute": colour.name, "required": 1, "variant_dimension": 1, "sort_order": 10}])
		category = self.new("PIM Category", category_code="piccheck", category_name="Picture check", is_group=0, enabled=1)
		model = self.new("PIM Product Model", product_name=NAME, product_family=family.name, primary_category=category.name)
		self.model = model.name
		self.new("PIM Localized Content", product_model=model.name, locale=primary_locale(), title=NAME, short_description="A practice product.", long_description="<p>A practice product. Not for sale.</p>")
		self.placed = []
		# The main one is placed last in the staff's order on purpose: a shop shows it first.
		for number, (role, order) in enumerate((("alternate_image", 10), ("alternate_image", 20), ("primary_image", 30))):
			asset = self.new("PIM Media Asset", asset_code=f"piccheck_{number}", asset_name=f"Picture check {number}", asset_kind="Image", source_type="External URL", external_url=urls[number], enabled=1)
			self.placed.append(self.new("PIM Product Media", product_model=model.name, media_asset=asset.name, media_role=role, enabled=1, sort_order=order).name)
		made = bulk_items.create_items(model.name, [{"erp_item": ITEMS[c], "values": {colour.name: options[c]}} for c in ITEMS], "1 piece")
		bad = [row["message"] for row in made["rows"] if not row["ok"]]
		if bad:
			raise SystemExit(f"could not add the items: {bad}")
		version_pictures.mark(self.placed[0], json.dumps([{"attribute": colour.name, "key": options["red"]}]))
		simple.set_place(model.name, self.surface, 1)
		self.problems("sent for checking", simple.send_for_check(model.name)["problems"])
		f.set_user(self.approver)
		try:
			for _ in range(2):
				if f.db.get_value("PIM Product Model", model.name, "editorial_state") != "Approved":
					self.problems("checked", simple.pass_product(model.name)["problems"])
		finally:
			f.set_user("Administrator")
		self.say(f.db.get_value("PIM Product Model", model.name, "editorial_state") == "Approved", "the practice product is approved")
		self.keep()

	def problems(self, what, found):
		if found:
			print(f"note, {what}: {found}")

	def send(self, what, prepare=True):
		"""Seal, work out this product alone, send it, and read it back from Medusa."""
		from cetech_commerce_bridge.medusa.client import MedusaClient
		from cetech_commerce_bridge.medusa.products import queue_products
		from cetech_commerce_bridge.sending.store_ids import reference_of
		from cetech_commerce_bridge.sending.worker import process_change
		from cetech_pim.services import simple

		f = self.f
		if prepare:
			self.problems("made ready", simple.make_ready_for_shops(self.model)["problems"])
		counts = queue_products(self.store, product=self.model, commit=self.commit)
		code = f.db.get_value("PIM Product Model", self.model, "product_model_code")
		change = f.get_all("Bridge Outgoing Change", filters={"external_instance": self.store, "business_key": f"product:{code}"}, fields=["name", "status"], order_by="creation desc", limit=1)
		self.last = {k: v for k, v in counts.items() if v}
		if change and change[0].status not in ("Sent", "Cancelled", "Replaced"):
			process_change(change[0].name, commit=self.commit)
		status, payload = f.db.get_value("Bridge Outgoing Change", change[0].name, ["status", "payload"]) if change else ("none", "{}")
		self.body = json.loads(payload)
		held = f.get_all("Bridge Send Attempt", fields=["outcome", "error_code", "error_message"], order_by="creation desc", limit=1)
		self.say(status == "Sent", f"{what}: sent to Medusa", f"{status} {self.last} {held}")
		product_id = reference_of(self.store, "PIM Product Model", self.model, "product")
		if not product_id:
			return {}
		# The store app's own reading leaves the pictures out, so they are asked for here.
		fields = "id,title,thumbnail,metadata,*images,*sales_channels,*variants,*variants.options"
		return MedusaClient(self.store).get(f"products/{product_id}", {"fields": fields}).data["product"]

	@staticmethod
	def pictures(product):
		return [row["url"] for row in product.get("images") or []]

	def take_up_again(self):
		"""Put the practice product of an earlier run back on the shop, approved as before."""
		from cetech_pim.services import simple

		f = self.f
		self.model = f.db.get_value("PIM SKU", {"erp_item": ITEMS["red"]}, "product_model")
		self.placed = [
			f.db.get_value("PIM Product Media", {"product_model": self.model, "media_asset": f.db.get_value("PIM Media Asset", {"asset_code": f"piccheck_{n}"})})
			for n in range(3)
		]
		for listing in f.get_all("PIM Listing", filters={"product_model": self.model, "enabled": 0}, pluck="name"):
			doc = f.get_doc("PIM Listing", listing)
			doc.enabled = 1
			doc.save()
		self.problems("sent for checking", simple._listings_on(self.model, ("Begin Enrichment", "Submit for Review")))
		f.set_user(self.approver)
		try:
			self.problems("checked", simple._listings_on(self.model, simple.FORWARD))
		finally:
			f.set_user("Administrator")
		self.keep()

	def run(self):
		from cetech_pim.services import shop_media

		f = self.f
		if f.db.exists("PIM SKU", {"erp_item": ITEMS["red"]}):
			urls = [f.db.get_value("PIM Media Asset", {"asset_code": f"piccheck_{n}"}, "external_url") for n in range(3)]
			self.take_up_again()
			shop_media.choose(self.model, self.surface, pictures="Shared")
		else:
			urls = self.addresses()
			if len(urls) < 3:
				raise SystemExit("REFUSED: fewer than three web pictures here to borrow. Nothing done")
			self.make(f.db.get_value("Bridge Store Connection", self.store, "store_price_list"), urls)
		red, other, main = urls

		got = self.send("1. the product")
		if not got:
			return
		self.say(self.pictures(got) == [main, red, other], "1. three pictures, the main one first", self.pictures(got))
		self.say(got.get("thumbnail") == main, "1. the main picture is the thumbnail", got.get("thumbnail"))
		variants = {row["sku"]: row for row in got["variants"]}
		by = {c: next((v for sku, v in variants.items() if c in json.dumps(v.get("options"), default=str).lower() or c in sku.lower()), {}) for c in ITEMS}
		self.say(by["red"].get("thumbnail") == red, "2. choosing Red shows the red picture", by["red"].get("thumbnail"))
		self.say((by["red"].get("metadata") or {}).get("cetech_variant_pictures") == [red], "2. Red's list of pictures", by["red"].get("metadata"))
		self.say(not by["blue"].get("thumbnail") and (by["blue"].get("metadata") or {}).get("cetech_variant_pictures") == [], "2. Blue has no picture of its own", by["blue"].get("metadata"))

		shop_media.choose(self.model, self.surface, pictures="Own Choice", chosen=json.dumps([self.placed[1]]))
		self.keep()
		got = self.send("3. own choice for this shop")
		self.say(self.pictures(got) == [other] and got.get("thumbnail") == other, "3. the shop shows only its own choice", self.pictures(got))

		shop_media.choose(self.model, self.surface, pictures="Kept in the Shop")
		self.keep()
		got = self.send("4. kept in the shop")
		self.say("images" not in self.body.get("product", {}) and "thumbnail" not in self.body.get("product", {}), "4. nothing is said about pictures", sorted(self.body.get("product", {})))
		self.say(self.pictures(got) == [other], "4. the shop's pictures stay as they were", self.pictures(got))

		shop_media.choose(self.model, self.surface, pictures="Shared")
		self.keep()
		got = self.send("5. shared again")
		self.say(self.pictures(got) == [main, red, other], "5. the shared pictures are back, in order", self.pictures(got))

		from cetech_commerce_bridge.medusa.products import channel_gates, queue_products

		other_shop = next(((c, g) for c, g in channel_gates(self.store).items() if g and g != self.surface), None)
		if other_shop:
			channel, surface = other_shop
			shop_media.choose(self.model, surface, pictures="Own Choice", chosen=json.dumps([self.placed[0]]))
			self.keep()
			got = self.send("5b. own choice for another shop on the same Medusa", prepare=False)
			sets = (got.get("metadata") or {}).get("cetech_media_by_channel") or {}
			self.say([row["url"] for row in (sets.get(channel) or {}).get("cetech_pictures", [])] == [red], "5b. that shop's own picture is in the product's data", sets)
			self.say(self.pictures(got) == [main, red, other], "5b. the first shop's pictures did not change", self.pictures(got))
		else:
			print("note: no other shop on this Medusa has a surface of its own, so 5b was left out")

		counts = queue_products(self.store, product=self.model, commit=self.commit)
		self.say(counts.listed == 0 and counts.unchanged == 1, "6. nothing is sent when nothing changed", dict(counts))
		self.say(not counts.waiting_pictures and not f.db.count("Bridge Picture Copy", {"media_asset": ["like", "piccheck%"]}), "6. with Picture Store off nothing waits or is copied")

	def take_off(self):
		from frappe.model.workflow import apply_workflow

		f = self.f
		for listing in f.get_all("PIM Listing", filters={"product_model": self.model, "enabled": 1}, pluck="name"):
			if f.db.get_value("PIM Listing", listing, "editorial_state") == "Approved":
				apply_workflow(f.get_doc("PIM Listing", listing), "Reopen")
			doc = f.get_doc("PIM Listing", listing)
			doc.enabled = 0
			doc.save()
		self.keep()
		got = self.send("7. taken off sale", prepare=False)
		self.say(not got.get("sales_channels"), "7. the practice product is in no sales channel", got.get("sales_channels"))


def main(argv):
	if len(argv) not in (4, 5) or argv[3] not in ("--look", "--run") or (argv[3] == "--run") != (len(argv) == 5):
		raise SystemExit(__doc__)
	import frappe

	frappe.init(site=argv[0], sites_path=".")
	frappe.connect()
	try:
		frappe.set_user("Administrator")
		check = Check(frappe, argv[1], argv[2], argv[4] if len(argv) == 5 else None)
		check.look()
		if argv[3] == "--run":
			try:
				check.run()
			except Exception as error:
				frappe.db.rollback()
				frappe.set_user("Administrator")
				check.say(False, "the check stopped", repr(error))
			finally:
				# Also after a failure: the practice product must not stay on sale.
				if getattr(check, "model", None) and frappe.db.exists("PIM Product Model", check.model):
					check.take_off()
			print("FAILED:" if check.failed else "ALL PASSED", check.failed or "")
	finally:
		frappe.db.rollback()
		frappe.destroy()
	return 1 if check.failed else 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
