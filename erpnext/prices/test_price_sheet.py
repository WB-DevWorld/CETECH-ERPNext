"""Tests of the decisions in price_sheet.py. Run: python -m unittest erpnext/prices/test_price_sheet.py"""

import csv
import os
import sys
import tempfile
import types
import unittest
import unittest.mock
from decimal import Decimal as D

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import price_sheet as ps  # noqa: E402


def row(product="SAMPLE-1", who="Everyone", start="1", price="95", name="Tiles"):
	return {"product": product, "name": name, "who_buys": who, "from_how_many": start, "price_for_one": price}


class TheSheet(unittest.TestCase):
	def read(self, *rows, samples=True):
		return ps.read_rows(rows, samples)

	def test_one_line_is_one_price_and_the_steps_come_in_order(self):
		got = self.read(row(start="50", price="1,085.00"), row(price="1,095.5"), row(who="Wholesaler", price="68"), row(who="everyone", start="10", price="1090"))
		self.assertEqual(got["SAMPLE-1"]["buyers"], {"Everyone": [(1, D("1095.5")), (10, D(1090)), (50, D("1085.00"))], "Wholesaler": [(1, D(68))]})

	def test_an_empty_line_is_passed_over(self):
		self.assertEqual(list(self.read(row(), row("", "", "", "", ""))), ["SAMPLE-1"])

	def test_one_wrong_line_refuses_the_whole_sheet(self):
		for wrong, said in (
			(row("SAMPLE-2", start="0"), "whole number"),
			(row("SAMPLE-2", start="2.5"), "whole number"),
			(row("SAMPLE-2", price="cheap"), "above 0"),
			(row("SAMPLE-2", price="0"), "above 0"),
			(row("SAMPLE-2", price="9.999"), "two decimals"),
			(row("SAMPLE-2", who=""), "missing"),
			(row("SAMPLE-2", start="5"), "from 1"),
			(row("SAMPLE-2", who="Wholesaler"), "no line for Everyone"),
			(row(start="10", price="95"), "cost less"),
			(row(start="10", price="96"), "cost less"),
			(row(), "same quantity"),
		):
			with self.assertRaisesRegex(ps.Refused, said, msg=str(wrong)):
				self.read(row(), wrong)

	def test_samples_and_products_never_share_a_sheet(self):
		with self.assertRaisesRegex(ps.Refused, "8311 is not a sample"):
			self.read(row("8311"))
		with self.assertRaisesRegex(ps.Refused, "is a sample, not a product"):
			self.read(row(), samples=False)
		self.assertEqual(list(self.read(row("8311"), samples=False)), ["8311"])

	def test_an_empty_sheet_is_refused(self):
		with self.assertRaisesRegex(ps.Refused, "no lines"):
			self.read()

	def test_the_columns_are_found_under_the_words_staff_see(self):
		with tempfile.TemporaryDirectory() as folder:
			path = os.path.join(folder, "sheet.csv")
			with open(path, "w", encoding="utf-8", newline="") as handle:
				csv.writer(handle).writerows([["Fill in one line for each price"], [], ["Product code", "Product name", "Who buys", "From how many", "Price for one", "Note"], ["8311", "Pump", "Everyone", 1, 48, ""]])
			self.assertEqual(ps.read_rows(ps.read_sheet(path), False)["8311"]["buyers"], {"Everyone": [(1, D(48))]})

	def test_a_missing_column_is_named(self):
		with tempfile.TemporaryDirectory() as folder:
			path = os.path.join(folder, "sheet.csv")
			with open(path, "w", encoding="utf-8") as handle:
				handle.write("product,name,from_how_many,price_for_one\n")
			with self.assertRaisesRegex(ps.Refused, "who_buys"):
				ps.read_sheet(path)


class WhatIsMade(unittest.TestCase):
	steps = [(1, D(95)), (10, D(90)), (50, D(85))]

	def test_each_rule_ends_where_the_next_begins_and_the_last_has_no_end(self):
		got = ps.rules_of("SAMPLE-1", "Everyone", self.steps)
		self.assertEqual([(rule["min_qty"], rule["max_qty"], rule["rate"]) for rule in got.values()], [(10, 49, 90.0), (50, 0, 85.0)])
		self.assertEqual(ps.rules_of("SAMPLE-1", "Everyone", self.steps[:1]), {})

	def test_as_a_percent_each_rule_says_what_comes_off_the_first_price(self):
		rules = ps.rules_of("SAMPLE-1", "Everyone", [(1, D(95)), (10, D(90)), (50, D("47.50"))], percent=True)
		self.assertEqual([rule["discount_percentage"] for rule in rules.values()], [5.263158, 50.0])
		self.assertEqual({(rule["rate_or_discount"], rule["rate"]) for rule in rules.values()}, {("Discount Percentage", 0.0)})
		self.assertEqual([(rule["min_qty"], rule["max_qty"]) for rule in rules.values()], [(10, 49), (50, 0)])
		for rule, price in zip(rules.values(), (90, 47.5), strict=True):
			self.assertEqual(round(95 * (1 - rule["discount_percentage"] / 100), 2), price)

	def test_a_rule_of_the_other_kind_is_not_the_same_rule(self):
		class Row(dict):
			__getattr__ = dict.get

		steps = [(1, D(95)), (10, D(90))]
		amount, percent = (ps.rules_of("SAMPLE-1", "Everyone", steps, percent=way)[10] for way in (False, True))
		self.assertTrue(ps.same_rule(Row(amount), amount))
		self.assertTrue(ps.same_rule(Row(percent, rate=90.0), percent))
		self.assertFalse(ps.same_rule(Row(amount), percent))
		self.assertFalse(ps.same_rule(Row(percent, discount_percentage=5.3), percent))

	def test_erpnext_is_asked_at_each_step_below_it_and_far_above_the_last(self):
		self.assertEqual(ps.questions(self.steps), [(1, D(95)), (9, D(95)), (10, D(90)), (49, D(90)), (50, D(85)), (507, D(85))])

	def test_a_step_that_begins_at_two_does_not_ask_for_one_twice(self):
		self.assertEqual(ps.questions([(1, D(5)), (2, D(4))]), [(1, D(5)), (2, D(4)), (27, D(4))])

	def test_the_shop_gets_a_groups_prices_with_the_vat(self):
		products = {"SAMPLE-1": {"name": "Tiles", "buyers": {"Everyone": self.steps, "Wholesaler": [(1, D(68))]}}}
		got = ps.for_the_shop(products, "20")[0]
		self.assertEqual((got["everyone"][0], got["groups"]), ([1, "95.00"], {"Wholesaler": [[1, "81.60"]]}))


class TheCostCentre(unittest.TestCase):
	def run_with(self, *words):
		return ps.parse(["site", "sheet.csv", "--back", "/nowhere/back.json", *words])

	def test_the_samples_may_name_one(self):
		_words, options, _on = self.run_with("--samples", "--cost-center", "Hardware Shop - CETECH")
		self.assertEqual(options["--cost-center"], "Hardware Shop - CETECH")

	def test_real_products_keep_their_own(self):
		with self.assertRaisesRegex(SystemExit, "for --samples only"):
			self.run_with("--cost-center", "Hardware Shop - CETECH")

	def test_only_one_that_a_sale_of_this_company_can_stand_on(self):
		right = {"name": "Hardware Shop - C", "company": "CETECH Ghana", "is_group": 0, "disabled": 0}
		for wrong in ({}, {"company": "Another"}, {"is_group": 1}, {"disabled": 1}, {"name": "hardware shop - c"}, None):
			have = None if wrong is None else types.SimpleNamespace(**{**right, **wrong})
			site = types.SimpleNamespace(db=types.SimpleNamespace(get_value=lambda *_a, _have=have, **_k: _have))
			if wrong == {}:
				ps.right_cost_center(site, right["name"], "CETECH Ghana")
			else:
				with self.assertRaisesRegex(ps.Refused, "no cost centre of CETECH Ghana", msg=str(wrong)):
					ps.right_cost_center(site, right["name"], "CETECH Ghana")


class AListInAnotherMoney(unittest.TestCase):
	"""A company that keeps its books in cedis and sells from a list in dollars, as FLAIROC does."""

	def asked(self, day_rate, listed="USD", order_in=None):
		sent = {}

		def get_item_details(ctx):
			sent.update(ctx)
			# What ERPNext 16 does: the list's price through the company's money and back at the order's rate.
			return {"price_list_rate": 100.0 * ctx["plc_conversion_rate"] / (day_rate if listed != "GHS" else 1)}

		site = types.SimpleNamespace(
			_dict=dict,
			get_cached_value=lambda *_a: "GHS",
			utils=types.SimpleNamespace(nowdate=lambda: "2026-12-27", flt=lambda value: float(value or 0)),
		)
		rates = types.SimpleNamespace(get_exchange_rate=lambda *_a: day_rate)
		details = types.SimpleNamespace(get_item_details=get_item_details)
		names = ("erpnext", "erpnext.setup", "erpnext.stock")
		modules = {name: types.ModuleType(name) for name in names}
		modules |= {"erpnext.setup.utils": rates, "erpnext.stock.get_item_details": details}
		run = types.SimpleNamespace(frappe=site, company="FLAIROC")
		with unittest.mock.patch.dict(sys.modules, modules):
			answer = ps.asked_of_erpnext(run, "SAMPLE-MACHINE", ps.EVERYONE, 1, {ps.EVERYONE: (None, "A list", listed)}, order_in)
		return answer, sent

	def test_the_days_rate_is_sent_for_both_so_the_price_stays_the_lists(self):
		answer, sent = self.asked(11.92)
		self.assertEqual((answer, sent["conversion_rate"], sent["plc_conversion_rate"]), (100.0, 11.92, 11.92))

	def test_an_order_in_the_companys_money_has_a_rate_of_one(self):
		_answer, sent = self.asked(11.92, order_in="GHS")
		self.assertEqual((sent["currency"], sent["price_list_currency"]), ("GHS", "USD"))
		self.assertEqual((sent["conversion_rate"], sent["plc_conversion_rate"]), (1, 11.92))

	def test_a_list_in_the_companys_own_money_asks_for_no_rate(self):
		answer, sent = self.asked(0, listed="GHS")
		self.assertEqual((answer, sent["conversion_rate"], sent["plc_conversion_rate"]), (100.0, 1, 1))

	def test_no_rate_is_said_and_not_guessed(self):
		with self.assertRaisesRegex(ps.Refused, "no exchange rate from USD to GHS"):
			self.asked(0)


class TheSamples(unittest.TestCase):
	def test_both_companies_samples_can_be_read(self):
		for name, count in (("samples_cetech_ghana.csv", 5), ("samples_flairoc.csv", 8)):
			self.assertEqual(len(ps.read_rows(ps.read_sheet(os.path.join(HERE, name)), True)), count)


if __name__ == "__main__":
	unittest.main()
