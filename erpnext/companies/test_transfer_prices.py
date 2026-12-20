"""Tests of transfer_prices.py without a site. Run: python -m unittest erpnext/companies/test_transfer_prices.py"""

import os
import sys
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.dirname(__file__))
import transfer_prices as tp  # noqa: E402


class Price(unittest.TestCase):
	def test_paint_tin_example(self):
		# GHS 240 on the shelf, VAT inside: 200 before VAT, less 3% = 194.00
		self.assertEqual(tp.transfer_price(240, 3, True), Decimal("194.00"))

	def test_before_vat_list(self):
		self.assertEqual(tp.transfer_price(200, 3, False), Decimal("194.00"))

	def test_cents_round_half_up(self):
		# 215 / 1.2 = 179.1666..., x 0.97 = 173.79166... -> 173.79
		self.assertEqual(tp.transfer_price(215, 3, True), Decimal("173.79"))

	def test_zero_commission(self):
		self.assertEqual(tp.transfer_price(120, 0, True), Decimal("100.00"))


class Plan(unittest.TestCase):
	def test_sets_keeps_and_lists(self):
		items = {"TIN": "KingSales", "BOX": "Fullfix", "LAMP": "Cosmic Electronics", "BRUSH": "KingSales"}
		retail = {"TIN": 240, "BOX": 120, "LAMP": 60}
		commissions = {"KingSales": 3, "Fullfix": 5, "Cosmic Electronics": None}
		transfer = {"TIN": 194.0, "BOX": 90}
		sets, right, listed = tp.plan(items, retail, commissions, transfer, True)
		self.assertEqual(right, ["TIN"])
		self.assertEqual(sets, [("BOX", 90, Decimal("95.00"))])
		self.assertEqual({i for i, _ in listed}, {"LAMP", "BRUSH"})

	def test_a_template_is_listed_not_priced(self):
		sets, right, listed = tp.plan({"SHIRT": "KingSales"}, {"SHIRT": 120}, {"KingSales": 3}, {}, True, {"SHIRT"})
		self.assertEqual((sets, right), ([], []))
		self.assertEqual([i for i, _ in listed], ["SHIRT"])
		self.assertIn("template", listed[0][1])


class Parse(unittest.TestCase):
	def test_defaults_and_options(self):
		self.assertEqual(tp.parse(["s"]), ("s", False, "Consolidated Businesses", "Standard Selling (incl. VAT)", False))
		self.assertEqual(tp.parse(["s", "--retail", "X", "--retail-before-vat", "--apply"]), ("s", True, "Consolidated Businesses", "X", True))
		with self.assertRaises(SystemExit):
			tp.parse(["s", "--nope"])


if __name__ == "__main__":
	unittest.main()
