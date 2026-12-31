"""Tests of parcel_paper.py and its template without a site.
Run: python -m unittest erpnext/receipts/test_parcel_paper.py (the template's tests need Jinja2)"""

import datetime
import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import parcel_paper  # noqa: E402

try:
	import jinja2
except ImportError:
	jinja2 = None

ORDERED = datetime.datetime(2026, 12, 28, 10, 0)
BEFORE = ORDERED - datetime.timedelta(days=9)
AFTER = ORDERED + datetime.timedelta(minutes=5)

KOJO = {"first_name": "Kojo", "last_name": "Mensah", "address_1": "Osu 4", "city": "Accra", "state": "AA", "country": "GH", "phone": "0244000401"}
ABENA = {"first_name": "Abena", "last_name": "Owusu", "address_1": "Adum 7", "city": "Kumasi", "state": "AH", "country": "GH"}
ADUM = "Adum 7<br>\nKumasi<br>\nAH<br>Ghana<br>\n<br>\n"


class Row(dict):
	__getattr__ = dict.get


def line(name="Measuring tape 5 m", code="TAPE", order="SO-1", so_detail="ROW-1"):
	row = Row(item_name=name, item_code=code, uom="Nos", qty=1, against_sales_order=order, so_detail=so_detail)
	row["get_formatted"] = lambda field: str(row[field])
	return row


def printed(doc=None, order=None, record=None, address=None, notes=None):
	"""The words on the paper, on one line. ``record``: the shop's order, None for a Delivery Note without one.
	``notes``: what each line of the Sales Order says about the way it goes, by its name."""
	doc = Row(
		{
			"name": "DN-1",
			"company": "Shop & Co",
			"customer_name": "Kojo Mensah",
			"posting_date": "2026-12-28",
			"shipping_address_name": "Address-1",
			"shipping_address": ADUM,
			"items": [line(order="SO-1" if record is not None else None)],
			**(doc or {}),
		}
	)
	store = None
	if record is not None:
		store = Row(
			{
				"order_number": "103",
				"customer_name": "Kojo Mensah",
				"customer_phone": "0244000401",
				"delivery_method": "To a bus station",
				"payment_method": "card",
				"date_paid": "2026-12-28",
				"store_record": json.dumps(record),
				**(order or {}),
			}
		)
	kept = Row({"address_title": "Abena Owusu", "modified": BEFORE, **(address or {})})

	def get_value(doctype, name, _fields, as_dict=False):
		if doctype == "Sales Order Item":
			return (notes or {}).get(name)
		return {"Bridge Store Order": store, "Address": kept, "Sales Order": ORDERED, "Country": "Togo"}[doctype]

	site = Row(
		db=Row(exists=lambda *_a: True, get_value=get_value), utils=Row(format_date=lambda value: str(value))
	)
	html = jinja2.Environment().from_string(parcel_paper.design()).render(
		doc=doc, frappe=site, _=lambda words: words, json=json
	)
	html = re.sub(r"<style>.*?</style>", "", html, flags=re.S)
	return " ".join(re.sub(r"<[^>]+>", " ", html).split())


@unittest.skipUnless(jinja2, "Jinja2 is not installed")
class Paper(unittest.TestCase):
	def test_a_parcel_for_somebody_else_names_that_person(self):
		words = printed(record={"billing": KOJO, "shipping": ABENA})
		self.assertIn("To Abena Owusu Adum 7 Kumasi Ashanti Ghana Phone 0244000401", words)
		self.assertIn("This is the number of Kojo Mensah, who ordered.", words)
		self.assertNotIn("Osu 4", words)
		self.assertNotIn("Look before it leaves", words)

	def test_a_medusa_order_reads_the_same(self):
		words = printed(
			record={
				"billing_address": KOJO,
				"shipping_address": {**ABENA, "country": None, "country_code": "gh", "phone": "0244000777"},
			}
		)
		self.assertIn("To Abena Owusu Adum 7 Kumasi Ashanti Ghana Phone 0244000777", words)
		self.assertNotIn("who ordered", words)

	def test_the_bus_station_or_that_none_is_written(self):
		record = {"billing": KOJO, "shipping": ABENA}
		words = printed(record=record, order={"customer_note": "Kejetia <b>station</b>"})
		self.assertIn("How it goes To a bus station The customer wrote Kejetia &lt;b&gt;station", words)
		self.assertIn("Car number Driver's name Driver's phone", words)
		self.assertNotIn("No station written", words)
		self.assertIn("No station written: phone the customer", printed(record=record))
		words = printed(record=record, order={"delivery_method": "Same day in Greater Accra"})
		self.assertIn("Received in good order", words)
		self.assertNotIn("station", words)

	def test_an_order_without_a_street_keeps_its_town_and_phone(self):
		words = printed(
			doc={"shipping_address": None, "shipping_address_name": None},
			record={"billing": {**ABENA, "address_1": "", "phone": "0244000299"}, "shipping": {}},
		)
		self.assertIn("To Abena Owusu Kumasi Ashanti Phone 0244000299", words)

	def test_an_older_address_that_was_taken_over(self):
		words = printed(
			doc={"shipping_address": "Adum 7<br>Flat 1<br>Kumasi<br>Phone: 0244000301<br>"},
			record={"billing": KOJO, "shipping": {**ABENA, "address_2": "Flat 9", "phone": "0244000302"}},
			address={"address_title": "Kojo Mensah"},
		)
		self.assertIn("To Abena Owusu Adum 7 Flat 9 Kumasi Ashanti Phone 0244000302 Look before it leaves", words)
		self.assertIn("Kojo Mensah, Adum 7, Flat 1, Kumasi, 0244000301. Send it there only if", words)

	def test_the_same_street_with_another_phone_number_is_told_apart(self):
		words = printed(
			doc={"shipping_address": ADUM + "Phone: 0244000301<br>"},
			record={"billing": KOJO, "shipping": {**ABENA, "phone": "024 400 0302"}},
		)
		self.assertIn("Phone 024 400 0302 Look before it leaves", words)
		words = printed(
			doc={"shipping_address": ADUM + "Phone: 0244000302<br>"},
			record={"billing": KOJO, "shipping": {**ABENA, "phone": "024 400 0302"}},
		)
		self.assertNotIn("Look before it leaves", words)

	def test_two_phone_numbers_in_one_box_are_both_printed_and_no_other_address(self):
		for kept, other in (("0244000302", False), ("0244000302 / 0200000302", False), ("0244000999", True)):
			words = printed(
				doc={"shipping_address": ADUM + f"Phone: {kept}<br>"},
				record={"billing": KOJO, "shipping": {**ABENA, "phone": "024 400 0302 / 020 000 0302"}},
			)
			self.assertIn("Phone 024 400 0302 / 020 000 0302", words)
			self.assertEqual("Look before it leaves" in words, other, kept)

	def test_an_address_changed_after_the_order_wins(self):
		words = printed(
			doc={"shipping_address": "Bantama 12<br>Kumasi<br>Phone: 0244000999<br>"},
			record={"billing": KOJO, "shipping": ABENA},
			address={"address_title": "Esi Owusu", "modified": AFTER},
		)
		self.assertIn("To Esi Owusu Bantama 12 Kumasi Phone 0244000999 Changed after the order.", words)
		self.assertIn("The shop's order says: Abena Owusu, Adum 7, Kumasi, Ashanti, 0244000401", words)

	def test_a_delivery_note_without_a_shops_order(self):
		words = printed(doc={"shipping_address": ADUM + "Phone: 0244000555<br>Email: a@example.com<br>"})
		self.assertIn("DN-1", words)
		self.assertIn("To Kojo Mensah Abena Owusu Adum 7 Kumasi AH Ghana Phone 0244000555", words)
		self.assertNotIn("example.com", words)
		self.assertNotIn("Order", words)
		self.assertIn("No phone number: ask a manager.", printed())

	def test_another_country_is_named_where_only_the_shop_knows_the_address(self):
		words = printed(
			doc={"shipping_address": None, "shipping_address_name": None},
			record={"shipping": {**ABENA, "city": "Lomé", "state": "AH", "country": "TG"}},
		)
		self.assertIn("Adum 7 Lomé AH Togo", words)

	def test_money_and_goods(self):
		record = {"billing": KOJO, "shipping": ABENA}
		words = printed(record=record, order={"payment_method": "cod", "date_paid": None})
		self.assertIn("Not paid yet: cash on delivery.", words)
		words = printed(record=record)
		self.assertNotIn("Not paid yet", words)
		self.assertIn("1 Nos Measuring tape 5 m TAPE", words)
		self.assertIn("Shop &amp; Co", words)

	def test_goods_that_came_back(self):
		words = printed(doc={"is_return": 1}, record={"billing": KOJO, "shipping": ABENA})
		self.assertIn("Goods that came back from Abena Owusu", words)
		self.assertNotIn("station", words)
		self.assertNotIn("Received in good order", words)


PLACE = "Practice shop (1 Practice Junction, Accra)"
BOTH = {
	"de_fulfilment": "Delivery and pickup",
	"de_delivery_option": "Pickup at Practice shop, To a bus station",
	"de_pickup_location": PLACE,
}
COLLECTS, DELIVERED = f"The customer collects it at {PLACE}.", "It is delivered to the customer."


@unittest.skipUnless(jinja2, "Jinja2 is not installed")
class TwoParts(unittest.TestCase):
	"""An order of which the customer collects one part and gets the rest delivered."""

	record = {"billing": KOJO, "shipping": ABENA}

	def test_the_parcel_names_its_own_way_and_says_that_the_rest_is_collected(self):
		for option in (BOTH["de_delivery_option"], "To a bus station, Pickup at Practice shop"):
			words = printed(
				record=self.record,
				order={**BOTH, "de_delivery_option": option},
				notes={"ROW-1": DELIVERED},
			)
			self.assertIn("To Abena Owusu Adum 7 Kumasi", words)
			self.assertIn(
				f"This is one part of the order. The customer collects the rest at {PLACE}. It is not in this parcel.",
				words,
			)
			self.assertIn("How it goes To a bus station No station written: phone the customer", words)
			self.assertEqual(words.count("Practice shop"), 1)
			self.assertIn("Car number", words)

	def test_the_collected_part_names_no_address_and_no_way(self):
		words = printed(record=self.record, order=BOTH, notes={"ROW-1": COLLECTS})
		self.assertIn(f"The customer collects this Abena Owusu At {PLACE} Phone 0244000401", words)
		self.assertIn("The rest of it is delivered and is not in this parcel.", words)
		for word in ("Adum 7", "How it goes", "station", "Car number"):
			self.assertNotIn(word, words)
		self.assertIn("Received in good order", words)

	def test_both_parts_on_one_paper_or_an_order_without_those_words_print_everything(self):
		both = {"items": [line(), line("Hammer", "HAMMER", so_detail="ROW-2")]}
		for notes in ({"ROW-1": COLLECTS, "ROW-2": DELIVERED}, {"ROW-1": DELIVERED}, {}):
			words = printed(doc=both, record=self.record, order=BOTH, notes=notes)
			self.assertIn(f"How it goes Pickup at Practice shop, To a bus station {PLACE}", words)
			self.assertNotIn("one part of the order", words)

	def test_an_order_that_is_collected_whole(self):
		order = {"de_fulfilment": "Pickup", "de_delivery_option": "Shop pickup", "de_pickup_location": PLACE}
		words = printed(
			record=self.record, order={**order, "payment_method": "cod", "date_paid": None, "customer_note": "At 4"}
		)
		self.assertIn(f"The customer collects this Abena Owusu At {PLACE} Phone 0244000401", words)
		self.assertIn("The customer wrote At 4", words)
		self.assertIn("Ask how much to collect before you hand it over.", words)
		for word in ("one part of the order", "How it goes", "Adum 7"):
			self.assertNotIn(word, words)
		words = printed(doc={"is_return": 1}, record=self.record, order=order)
		self.assertIn("Goods that came back from Abena Owusu Adum 7", words)


class Parse(unittest.TestCase):
	def test_options(self):
		self.assertEqual(parcel_paper.parse(["s"]), ("s", False, False, False))
		self.assertEqual(parcel_paper.parse(["s", "--first", "--apply"]), ("s", True, False, True))
		for argv in ([], ["--apply"], ["s", "t"], ["s", "--till"]):
			with self.assertRaises(SystemExit):
				parcel_paper.parse(argv)

	def test_the_paper_shows_no_prices(self):
		html = parcel_paper.design()
		for word in ("rate", "amount", "grand_total"):
			self.assertNotIn(f'"{word}"', html)


if __name__ == "__main__":
	unittest.main()
